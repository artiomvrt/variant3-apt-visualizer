"""Получение зависимостей из индекса Ubuntu Packages."""

import gzip
import re
from urllib.error import URLError
from urllib.request import Request, urlopen


REQUEST_TIMEOUT = 20
GZIP_HEADER = b"\x1f\x8b"


def packages_url(repository: str) -> str:
    """Возвращает URL файла Packages или Packages.gz."""
    if repository.endswith(("Packages", "Packages.gz")):
        return repository
    return repository.rstrip("/") + "/Packages.gz"


def read_packages_index(repository: str) -> str:
    """Скачивает и распаковывает индекс пакетов без apt и библиотек."""
    request = Request(
        packages_url(repository),
        headers={"User-Agent": "variant3-apt-visualizer"},
    )
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            content = response.read()
        if content.startswith(GZIP_HEADER):
            content = gzip.decompress(content)
        return content.decode("utf-8")
    except (OSError, URLError, UnicodeDecodeError) as error:
        message = f"Не удалось прочитать индекс Packages: {error}"
        raise ValueError(message) from error


def parse_packages(text: str) -> list[dict[str, str]]:
    """Разбирает записи формата Debian Packages."""
    records = []
    stanzas = re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip())
    for stanza in stanzas:
        record: dict[str, str] = {}
        current_field = ""
        for line in stanza.splitlines():
            if line.startswith((" ", "\t")) and current_field:
                record[current_field] += " " + line.strip()
            elif ":" in line:
                current_field, value = line.split(":", 1)
                record[current_field] = value.strip()
        if "Package" in record and "Version" in record:
            records.append(record)
    return records


def split_dependency_groups(value: str) -> list[str]:
    """Разделяет зависимости по запятым вне скобок версий."""
    groups = []
    start = 0
    depth = 0
    for position, character in enumerate(value):
        if character == "(":
            depth += 1
        elif character == ")":
            depth = max(0, depth - 1)
        elif character == "," and depth == 0:
            groups.append(value[start:position])
            start = position + 1
    groups.append(value[start:])
    return groups


def dependency_names(value: str) -> list[str]:
    """Возвращает имена первых вариантов зависимостей."""
    names = []
    for group in split_dependency_groups(value):
        alternative = group.split("|", 1)[0].strip()
        match = re.match(r"([A-Za-z0-9][A-Za-z0-9+.-]*)", alternative)
        if match and match.group(1) not in names:
            names.append(match.group(1))
    return names


def find_package(
    records: list[dict[str, str]], package: str, version: str = ""
) -> dict[str, str] | None:
    """Находит пакет, при необходимости сверяя его версию."""
    for record in records:
        if record.get("Package") != package:
            continue
        if not version or record.get("Version") == version:
            return record
    return None


def dependencies_for(record: dict[str, str]) -> list[str]:
    """Собирает Pre-Depends и Depends для одной записи пакета."""
    fields = ", ".join(
        (record.get("Pre-Depends", ""), record.get("Depends", ""))
    )
    return dependency_names(fields)


def dependencies_for_name(
    records: list[dict[str, str]],
    package: str,
    root_package: str,
    root_version: str,
) -> list[str]:
    """Возвращает зависимости узла, сохраняя заданную версию корня."""
    version = root_version if package == root_package else ""
    record = find_package(records, package, version)
    return dependencies_for(record) if record else []


def direct_dependencies(
    records: list[dict[str, str]], package: str, version: str
) -> list[str]:
    """Возвращает прямые зависимости выбранной версии пакета."""
    record = find_package(records, package, version)
    if record is None:
        raise ValueError(f"Пакет {package} версии {version} не найден.")
    return dependencies_for(record)

