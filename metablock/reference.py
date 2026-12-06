from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from typing_extensions import Annotated, Doc

from .components import Manager
from .schema import Country, PhotoProvider
from .utils import compact_dict


@dataclass
class Countries(Manager):
    """List the countries known to the API"""

    path: ClassVar[str] = "countries"

    async def get_list(
        self,
        *,
        search: Annotated[
            str | None, Doc("Search string to match country names (fuzzy search)")
        ] = None,
        alpha_2: Annotated[
            str | None, Doc("Search string to match country alpha-2 codes")
        ] = None,
        alpha_3: Annotated[
            str | None, Doc("Search string to match country alpha-3 codes")
        ] = None,
    ) -> list[Country]:
        """List of countries"""
        data = await self.cli.get(
            self.url,
            params=compact_dict(search=search, alpha_2=alpha_2, alpha_3=alpha_3),
        )
        return [Country(**c) for c in data]


@dataclass
class Photos(Manager):
    """Fetch photos from the photo providers"""

    path: ClassVar[str] = "photos"

    async def get(self, provider: PhotoProvider | str, photo_id: str) -> dict:
        """Fetch a photo"""
        return await self.cli.get(f"{self.url}/{provider}/{photo_id}")
