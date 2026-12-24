"""The commands of `qm` and their reference page, from the operations of a spec"""

import re
from typing import TYPE_CHECKING, Any

from spec import Operation, Param, ref_name, unwrap

if TYPE_CHECKING:
    from rust import Types

# options every command has
GLOBAL = {"all", "api-token", "api-url", "json", "org-id", "help"}


def fields(op: Operation, types: "Types") -> list[Param]:
    """The fields of the body of an operation"""
    if op.body is None:
        return []
    schema = types.spec.schemas[ref_name(op.body)]
    required = schema.get("required", [])
    return [
        Param(
            name=key,
            schema=prop,
            doc=prop.get("description", "").strip(),
            required=key in required,
        )
        for key, prop in schema.get("properties", {}).items()
    ]


def kind(param: Param, types: "Types") -> str:
    schema, _ = unwrap(param.schema)
    if "contentMediaType" in schema or schema.get("format") == "binary":
        return "File"
    if "$ref" in schema:
        return "Text" if "enum" in types.spec.schemas[ref_name(schema)] else "Json"
    if schema.get("type") == "array":
        items, _ = unwrap(schema.get("items", {}))
        enum = "enum" in types.spec.schemas.get(ref_name(items), {})
        return "Texts" if enum or items.get("type") == "string" else "Json"
    return {"string": "Text", "integer": "Json", "number": "Json", "boolean": "Json"}.get(
        schema.get("type", ""), "Json"
    )


def help_text(param: Param, types: "Types") -> str:
    """First paragraph of the description, with the values of an enum"""
    text = " ".join(param.doc.split("\n\n")[0].split())
    schema, _ = unwrap(param.schema)
    if schema.get("type") == "array":
        schema, _ = unwrap(schema.get("items", {}))
    values = types.spec.schemas.get(ref_name(schema), {}).get("enum", [])
    if 0 < len(values) <= 12:
        text = f"{text.rstrip('.')}. " if text else ""
        text += f"One of: {', '.join(str(v) for v in values)}"
    return text


def flag(name: str) -> str:
    from rust import kebab

    return kebab(name)


def args(params: list[Param], types: "Types") -> str:
    from rust import string

    return "".join(
        f"Arg {{ name: {string(p.name)}, flag: {string(flag(p.name))},"
        f" help: {string(help_text(p, types))}, kind: Kind::{kind(p, types)},"
        f" required: {str(p.required).lower()} }},\n"
        for p in params
    )


def check(op: Operation, body: list[Param]) -> None:
    names = [flag(p.name) for p in op.path_params + op.query + body]
    repeated = {n for n in names if names.count(n) > 1 or n in GLOBAL}
    if repeated:
        raise ValueError(f"{op.id}: options {sorted(repeated)} are used twice")


def groups(types: "Types") -> dict[str, list[Operation]]:
    out: dict[str, list[Operation]] = {}
    for op in types.spec.operations:
        out.setdefault(flag(op.tag), []).append(op)
    return dict(sorted(out.items()))


def commands(types: "Types") -> str:
    from rust import string

    out = "use crate::operation::{Arg, BodyKind, Kind, Operation};\n\n"
    out += "pub const OPERATIONS: &[Operation] = &[\n"
    for group, operations in groups(types).items():
        for op in operations:
            body = fields(op, types)
            check(op, body)
            body_kind = "Form" if op.multipart else "Json" if body else "Empty"
            out += (
                f"Operation {{\ngroup: {string(group)},\nname: {string(flag(op.id))},\n"
                f"about: {string(op.summary)},\n"
                f"method: {string(op.method.upper())},\npath: {string(op.path)},\n"
                f"path_args: &[{args(op.path_params, types)}],\n"
                f"query: &[{args(op.query, types)}],\n"
                f"body: BodyKind::{body_kind},\n"
                f"body_required: {str(op.body_required).lower()},\n"
                f"fields: &[{args(body, types)}],\n"
                f"paginated: {str(op.paginated).lower()},\n}},\n"
            )
    return out + "];\n"


def cell(text: str) -> str:
    return re.sub(r"([|<>])", r"\\\1", text)


def reference(types: "Types") -> str:
    out = (
        "# qm commands\n\n"
        "Every command of [`qm`](qm.md), generated from the API spec. An option in\n"
        "bold is required.\n"
    )
    for group, operations in groups(types).items():
        out += f"\n## {group}\n"
        for op in operations:
            body = fields(op, types)
            usage = " ".join(
                ["qm", group, flag(op.id)]
                + [f"<{p.name.upper()}>" for p in op.path_params]
                + (["[OPTIONS]"] if op.query or body else [])
            )
            out += f"\n### {flag(op.id)}\n\n{op.summary}.\n\n```\n{usage}\n```\n"
            rows = op.path_params + op.query + body
            if rows:
                out += "\n| Option | Description |\n|---|---|\n"
            for p in rows:
                name = f"`{p.name.upper()}`" if p in op.path_params else f"`--{flag(p.name)}`"
                if p.required and p not in op.path_params:
                    name = f"**{name}**"
                out += f"| {name} | {cell(help_text(p, types))} |\n"
    return out
