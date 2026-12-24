"""Reads an OpenAPI spec into the operations and models of a client"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator

METHODS = ("get", "post", "put", "patch", "delete")
REF = "#/components/schemas/"

# operations with the same id in the spec, by method and path
OPERATION_IDS = {
    ("get", "/ai/org/agents"): "get_org_agents",
    ("get", "/ai/org/agents/{agent_id}"): "get_org_agent",
}


@dataclass
class Param:
    name: str
    schema: dict[str, Any]
    doc: str
    required: bool


@dataclass
class Operation:
    id: str
    method: str
    path: str
    tag: str
    summary: str
    doc: str
    path_params: list[Param] = field(default_factory=list)
    query: list[Param] = field(default_factory=list)
    body: dict[str, Any] | None = None
    body_required: bool = False
    multipart: bool = False
    # None when the response has no content
    result: dict[str, Any] | None = None

    @property
    def paginated(self) -> bool:
        return any(p.name == "cursor" for p in self.query)

    def schemas(self) -> Iterator[dict[str, Any]]:
        for param in self.path_params + self.query:
            yield param.schema
        if self.body:
            yield self.body
        if self.result:
            yield self.result

    def signature(self) -> Any:
        """What the method of the operation depends on"""
        return (
            self.id,
            self.method,
            self.path,
            [(p.name, plain(p.schema)) for p in self.path_params],
            [(p.name, p.required, plain(p.schema)) for p in self.query],
            plain(self.body),
            self.body_required,
            self.multipart,
            plain(self.result),
        )


def plain(schema: Any) -> Any:
    """A schema without its texts"""
    if isinstance(schema, dict):
        return {
            k: plain(v)
            for k, v in schema.items()
            if not (k in ("title", "description", "example") and isinstance(v, str))
        }
    if isinstance(schema, list):
        return [plain(v) for v in schema]
    return schema


def ref_name(schema: dict[str, Any]) -> str:
    return schema.get("$ref", "").removeprefix(REF)


def unwrap(schema: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """The schema without null and single element unions, and whether it had null"""
    nullable = bool(schema.get("nullable"))
    for key in ("anyOf", "oneOf", "allOf"):
        if key in schema:
            options = [
                s
                for s in schema[key]
                if s.get("type") != "null" and set(s) - {"description", "title"}
            ]
            nullable = nullable or {"type": "null"} in schema[key]
            if len(options) == 1:
                inner, inner_nullable = unwrap(options[0])
                return inner, nullable or inner_nullable
    return schema, nullable


def refs(schema: Any) -> Iterator[str]:
    """Names of the models a schema refers to directly"""
    if isinstance(schema, dict):
        if isinstance(schema.get("$ref"), str):
            yield ref_name(schema)
        for key, value in schema.items():
            if key != "discriminator":
                yield from refs(value)
    elif isinstance(schema, list):
        for value in schema:
            yield from refs(value)


class Spec:
    def __init__(self, path: Path) -> None:
        data = json.loads(path.read_text())
        self.schemas: dict[str, dict[str, Any]] = data["components"]["schemas"]
        self.operations = sorted(self._operations(data), key=lambda o: o.id)
        ids = [o.id for o in self.operations]
        if repeated := {i for i in ids if ids.count(i) > 1}:
            raise ValueError(f"{path}: repeated operation ids {sorted(repeated)}")

    def _operations(self, data: dict[str, Any]) -> Iterator[Operation]:
        for path, item in data["paths"].items():
            for method in METHODS:
                if method not in item:
                    continue
                spec = item[method]
                op = Operation(
                    id=OPERATION_IDS.get((method, path), spec["operationId"]),
                    method=method,
                    path=path,
                    tag=(spec.get("tags") or ["Other"])[0],
                    summary=spec.get("summary", "").strip(),
                    doc=spec.get("description", "").strip(),
                )
                params = {p["name"]: p for p in spec.get("parameters", [])}
                for name in re.findall(r"{(\w+)}", path):
                    op.path_params.append(self._param(params[name]))
                op.query = [
                    self._param(p) for p in params.values() if p["in"] == "query"
                ]
                if body := spec.get("requestBody"):
                    media, content = next(iter(body["content"].items()))
                    op.multipart = media.startswith("multipart/")
                    op.body, _ = unwrap(content["schema"])
                    op.body_required = bool(body.get("required"))
                for status, response in spec["responses"].items():
                    if status.startswith("2") and response.get("content"):
                        op.result = next(iter(response["content"].values())).get(
                            "schema", {}
                        )
                        break
                yield op

    def _param(self, param: dict[str, Any]) -> Param:
        return Param(
            name=param["name"],
            schema=param["schema"],
            doc=(
                param.get("description") or param["schema"].get("description") or ""
            ).strip(),
            required=bool(param.get("required")),
        )

    def closure(self, names: Iterator[str] | set[str]) -> set[str]:
        """The models and every model they refer to"""
        found: set[str] = set()
        todo = list(names)
        while todo:
            name = todo.pop()
            if name not in found:
                found.add(name)
                todo.extend(refs(self.schemas[name]))
        return found

    def request_models(self) -> set[str]:
        """The models sent in the body of a request"""
        return self.closure({n for o in self.operations for n in refs(o.body)})

    def patch_models(self) -> set[str]:
        """The models which are the body of a partial update"""
        return {
            n for o in self.operations if o.method == "patch" for n in refs(o.body)
        }


def shared_models(a: Spec, b: Spec) -> set[str]:
    """The models which are the same in both specs, with all they refer to"""
    same = {
        n
        for n in a.schemas.keys() & b.schemas.keys()
        if plain(a.schemas[n]) == plain(b.schemas[n])
    }
    return {n for n in same if a.closure({n}) <= same}


def shared_operations(a: Spec, b: Spec) -> set[str]:
    """Ids of the operations which are the same in both specs"""
    models = shared_models(a, b)
    others = {o.id: o for o in b.operations}
    return {
        o.id
        for o in a.operations
        if o.id in others
        and o.signature() == others[o.id].signature()
        and {n for s in o.schemas() for n in refs(s)} <= models
    }
