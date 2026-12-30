<!-- Banner -->
![alt Banner of the ODP Dusseldorf package](https://raw.githubusercontent.com/klaasnicolaas/python-dusseldorf/main/assets/header_dusseldorf-min.png)

<!-- PROJECT SHIELDS -->
[![GitHub Release][releases-shield]][releases]
[![Python Versions][python-versions-shield]][pypi]
![Project Stage][project-stage-shield]
![Project Maintenance][maintenance-shield]
[![License][license-shield]](LICENSE)

[![GitHub Activity][commits-shield]][commits-url]
[![PyPi Downloads][downloads-shield]][downloads-url]
[![GitHub Last Commit][last-commit-shield]][commits-url]
[![Open in Dev Containers][devcontainer-shield]][devcontainer]

[![Build Status][build-shield]][build-url]
[![Typing Status][typing-shield]][typing-url]
[![Code Coverage][codecov-shield]][codecov-url]
[![OpenSSF Scorecard][scorecard-shield]][scorecard-url]

Asynchronous Python client for the open datasets of Dusseldorf (Germany).

## About

A python package with which you can retrieve data from the Open Data Platform of Dusseldorf via [their API][api]. This package was initially created to only retrieve parking data from the API, but the code base is made in such a way that it is easy to extend for other datasets from the same platform.

## Installation

```bash
pip install dusseldorf
```

## Datasets

You can read the following datasets with this package:

- [Disabled parking spaces / allgemeinen Behindertenparkplätze][disabled_parking]
- [Park and rides locations / Park + Ride Anlagen][park_and_rides] (35)
- [Garage locations / Parkhäuser][garages] (55)

There are a number of parameters you can set to retrieve the data:

- **limit** (default: 10) - How many results you want to retrieve.

<details>
    <summary>Click here to get more details</summary>

### Disabled parking spaces

Use `await client.parking_collection()` for an all-or-error WFS response.
Each record exposes the full feature `id`, the parsed `parking` model and the
original `source_attributes`. The client checks matched, returned and unique
counts and rejects partial responses. The selection covers published points,
not a verified count of every bay in the city. `disabled_parkings()` still
returns a list. Both methods preserve an unknown capacity as `None`.

| Variable | Type | Description |
| :------- | :--- | :---------- |
| `entry_id` | string | The ID of the parking spot |
| `number` | integer or None | The number of parking spots on this location |
| `address` | string | The address of the parking spot |
| `district` | string | The district location of the parking spot |
| `time_limit` | string | Some locations have window times where the location is only specific for disabled parking, outside these times everyone is allowed to park there |
| `note` | string | Some locations have a note about the parking spot |
| `longitude` | float | The longitude of the parking spot |
| `latitude` | float | The latitude of the parking spot |
| `last_update` | datetime | The last time the data was updated |

### Park and Rides

| Variable | Type | Description |
| :------- | :--- | :---------- |
| `entry_id` | integer | The ID of the park and ride |
| `name` | string | The name of the park and ride |
| `address` | string | The address of the park and ride |
| `district` | integer | The district number of the park and ride |
| `neighbourhood` | string | The neighbourhood of the park and ride |
| `public_transport` | string | The public transport lines that is nearby |
| `longitude` | float | The longitude of the park and ride |
| `latitude` | float | The latitude of the park and ride |

### Garages

| Variable | Type | Description |
| :------- | :--- | :---------- |
| `entry_id` | integer | The ID of the garage |
| `name` | string | The name of the garage |
| `address` | string | The address of the garage |
| `location` | string | In which postcode area the garage is located |
| `longitude` | float | The longitude of the garage |
| `latitude` | float | The latitude of the garage |

</details>

## Example

```python
import asyncio

from dusseldorf import ODPDusseldorf


async def main() -> None:
    """Show example on using the Dusseldorf API client."""
    async with ODPDusseldorf() as client:
        disabled_parkings = await client.disabled_parkings()
        park_and_rides = await client.park_and_rides()
        garages = await client.garages()

        print(disabled_parkings)
        print(park_and_rides)
        print(garages)


if __name__ == "__main__":
    asyncio.run(main())
```

## Use cases

[NIPKaart.nl][nipkaart]

A website that provides insight into where disabled parking spaces are, based on
data from users and municipalities. Operates mainly in the Netherlands, but also
has plans to process data from abroad.

## Contributing

This is an active open-source project. We are always open to people who want to
use the code or contribute to it.

We've set up a separate document for our
[contribution guidelines](CONTRIBUTING.md).

Thank you for being involved! :heart_eyes:

## Setting up development environment

The simplest way to begin is by utilizing the [Dev Container][devcontainer]
feature of Visual Studio Code or by opening a CodeSpace directly on GitHub.
By clicking the button below you immediately start a Dev Container in Visual Studio Code.

[![Open in Dev Containers][devcontainer-shield]][devcontainer]

This Python project relies on [uv][uv] as its dependency manager,
providing comprehensive management and control over project dependencies.

You need at least:

- Python 3.13+
- [uv][uv-install]

### Installation

Install all packages, including all development requirements:

```bash
uv sync --locked
```

_uv creates a project virtual environment in `.venv` and installs the locked dependencies._

### Prek

This repository uses the [prek][prek] framework, all changes
are linted and tested with each commit. To setup the prek check, run:

```bash
uv run prek install
```

And to run all checks and tests manually, use the following command:

```bash
uv run prek run --all-files
```

### Testing

It uses [pytest](https://docs.pytest.org/en/stable/) as the test framework. To run the tests:

```bash
uv run pytest
```

To update the [syrupy](https://github.com/tophat/syrupy) snapshot tests:

```bash
uv run pytest --snapshot-update
```

## License

MIT License

Copyright (c) 2022-2026 Klaas Schoute

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

[api]: https://opendata.duesseldorf.de/
[nipkaart]: https://www.nipkaart.nl

[disabled_parking]: https://opendata.duesseldorf.de/dataset/allgemeine-behindertenparkpl%C3%A4tze-d%C3%BCsseldorf
[park_and_rides]: https://opendata.duesseldorf.de/dataset/park-and-ride-anlagen-d%C3%BCsseldorf
[garages]: https://opendata.duesseldorf.de/dataset/parkh%C3%A4user-d%C3%BCsseldorf

<!-- MARKDOWN LINKS & IMAGES -->
[build-shield]: https://github.com/klaasnicolaas/python-dusseldorf/actions/workflows/tests.yaml/badge.svg
[build-url]: https://github.com/klaasnicolaas/python-dusseldorf/actions/workflows/tests.yaml
[commits-shield]: https://img.shields.io/github/commit-activity/y/klaasnicolaas/python-dusseldorf.svg
[commits-url]: https://github.com/klaasnicolaas/python-dusseldorf/commits/main
[codecov-shield]: https://codecov.io/gh/klaasnicolaas/python-dusseldorf/branch/main/graph/badge.svg?token=3eJrHm0kV5
[codecov-url]: https://codecov.io/gh/klaasnicolaas/python-dusseldorf
[devcontainer-shield]: https://img.shields.io/static/v1?label=Dev%20Containers&message=Open&color=blue&logo=visualstudiocode
[devcontainer]: https://vscode.dev/redirect?url=vscode://ms-vscode-remote.remote-containers/cloneInVolume?url=https://github.com/klaasnicolaas/python-dusseldorf
[downloads-shield]: https://img.shields.io/pypi/dm/dusseldorf
[downloads-url]: https://pypistats.org/packages/dusseldorf
[license-shield]: https://img.shields.io/github/license/klaasnicolaas/python-dusseldorf.svg
[last-commit-shield]: https://img.shields.io/github/last-commit/klaasnicolaas/python-dusseldorf.svg
[maintenance-shield]: https://img.shields.io/maintenance/yes/2026.svg
[project-stage-shield]: https://img.shields.io/badge/project%20stage-experimental-yellow.svg
[pypi]: https://pypi.org/project/dusseldorf/
[python-versions-shield]: https://img.shields.io/pypi/pyversions/dusseldorf
[typing-shield]: https://github.com/klaasnicolaas/python-dusseldorf/actions/workflows/typing.yaml/badge.svg
[typing-url]: https://github.com/klaasnicolaas/python-dusseldorf/actions/workflows/typing.yaml
[releases-shield]: https://img.shields.io/github/release/klaasnicolaas/python-dusseldorf.svg
[releases]: https://github.com/klaasnicolaas/python-dusseldorf/releases

[uv-install]: https://docs.astral.sh/uv/getting-started/installation/
[uv]: https://docs.astral.sh/uv/
[prek]: https://github.com/j178/prek
[scorecard-shield]: https://api.scorecard.dev/projects/github.com/klaasnicolaas/python-dusseldorf/badge
[scorecard-url]: https://scorecard.dev/viewer/?uri=github.com/klaasnicolaas/python-dusseldorf
