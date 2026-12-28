"""The committed files of a clone of a repository of the W3C. Needs pyoxigraph."""
from __future__ import annotations

import io
import subprocess
import tarfile
from pathlib import Path

from graphs import Graph


class Clone:
    """Files at one commit. `address` is where the W3C publishes the folder `folder`."""

    def __init__(self, place: Path, revision: str, folder: str, address: str) -> None:
        self.place, self.folder, self.address = place, folder, address
        self.commit = self.git('rev-parse', f'{revision}^{{commit}}').decode().strip()
        self.date = self.git('show', '-s', '--format=%cs', self.commit).decode().strip()
        with tarfile.open(fileobj=io.BytesIO(self.git('archive', self.commit, folder))) as archive:
            self.files = {member.name: archive.extractfile(member).read() for member in archive if member.isfile()}
        self.graphs: dict[str, Graph] = {}

    def git(self, *arguments: str) -> bytes:
        return subprocess.run(['git', '-C', self.place, *arguments], check=True, stdout=subprocess.PIPE).stdout

    def checksums(self) -> dict[str, str]:
        """What Git itself says about each file: a checksum that we did not calculate."""
        lines = self.git('ls-tree', '-r', '-z', self.commit, self.folder).decode().split('\0')
        return {path: words.split()[2] for words, _, path in (line.partition('\t') for line in lines if line)}

    def path(self, address: str) -> str:
        """The place in the repository of a published address."""
        if not address.startswith(self.address):
            raise ValueError(f'{address} is not in {self.folder}')
        return self.folder + address.removeprefix(self.address)

    def graph(self, path: str) -> Graph:
        if path not in self.graphs:
            self.graphs[path] = Graph(self.files[path], self.address + path.removeprefix(self.folder))
        return self.graphs[path]
