# Power Plant API

A REST API built with **FastAPI** that calculates a power production plan from a requested load, fuel prices, and a list of available power plants.

The API exposes two endpoints:

- `POST /api/v1/powerplants`: returns the production assigned to each power plant. Some of them can be zero if not used.
- `POST /api/v1/powerplantsDetailed`: returns a more detailed production plan, including the requested load, total provided load, estimated total cost, and power plant information.

## Table of contents

- [Project structure](#project-structure)
- [Technologies](#technologies)
- [How it works](#how-it-works)
- [Request format](#request-format)
- [API endpoints](#api-endpoints)
- [Input validation and errors](#input-validation-and-errors)
- [Installation](#installation)
- [Run locally](#run-locally)
- [Run with Docker](#run-with-docker)
- [Interactive API documentation](#interactive-api-documentation)

## Project structure

```text
power-plant-api/
├── api/
│   └── routes.py
├── schemas/
│   └── request.py
├── service/
│   ├── productionPlan.py
│   └── validation.py
├── main.py
├── pyproject.toml
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

### Modules

| Module | Responsibility |
|---|---|
| `main.py` | Creates the FastAPI application and registers the API router under the `/api/v1` prefix. |
| `api/routes.py` | Defines the HTTP endpoints, invokes input validation and production-planning services. It also calls the validation so the input data is correct and coherent. If not a HTTP responses with the error is done. |
| `schemas/request.py` | Defines the Pydantic models used to validate incoming requests and structure API responses. |
| `service/validation.py` | Checks business rules for the requested load, fuel prices, and power plant parameters. |
| `service/productionPlan.py` | Calculates the priority of each power plant given the merit (calculated as the cost of power/hour for each plant) and determines the production plan. |
| `pyproject.toml` | Declares project metadata, runtime dependencies, build configuration, and optional development tools. |
| `Dockerfile` | Defines how to build and run the application in a Docker container. |

## Technologies

- **Python 3.10+**
- **FastAPI** — REST API framework.
- **Pydantic 2** — request data modelling and validation.
- **Uvicorn** — ASGI server.
- **Docker** — containerization.

## How it works

The API receives a JSON request containing:

1. The electricity load that must be supplied.
2. Fuel prices and the available wind generation percentage.
3. The available power plants and their technical parameters.

The request follows this processing flow:

1. FastAPI parses the JSON body and validates its structure against `PowerContextRequest`.
2. The route calls `validateRequest()` to check the business rules.
3. The production service calculates each power plant's merit.
4. The production service sorts the plants by merit and allocates production to meet the requested load, taking plant minimum and maximum production limits into account.
5. The selected endpoint formats and returns the result.

### Merit calculation

The current implementation calculates merit as follows:

| Power plant type | Merit calculation (eur/MWh) |
|---|---|
| `gasfired` | `gas price / efficiency + 0.3 * co2 price` |
| `turbojet` | `kerosine price / efficiency` |
| `windturbine` | `0` |

For wind turbines, the available wind percentage is also applied to the plant's `pmin` and `pmax` values.

The production planner sorts power plants by ascending merit and allocates production in that order. It uses the plants' minimum and maximum production limits when deciding how much each plant can provide.


## Request format

Both endpoints expect the same JSON body. The differences are in the response payload.

### Example request

```json
{
  "load": 480,
  "fuels": {
    "gas(euro/MWh)": 13.4,
    "kerosine(euro/MWh)": 50.8,
    "co2(euro/ton)": 20,
    "wind(%)": 60
  },
  "powerplants": [
    {
      "name": "gasfiredbig1",
      "type": "gasfired",
      "efficiency": 0.53,
      "pmin": 100,
      "pmax": 460
    },
    {
      "name": "gasfiredbig2",
      "type": "gasfired",
      "efficiency": 0.53,
      "pmin": 100,
      "pmax": 460
    },
    {
      "name": "gasfiredsomewhatsmaller",
      "type": "gasfired",
      "efficiency": 0.37,
      "pmin": 40,
      "pmax": 210
    },
    {
      "name": "tj1",
      "type": "turbojet",
      "efficiency": 0.3,
      "pmin": 0,
      "pmax": 16
    },
    {
      "name": "windpark1",
      "type": "windturbine",
      "efficiency": 1,
      "pmin": 0,
      "pmax": 150
    },
    {
      "name": "windpark2",
      "type": "windturbine",
      "efficiency": 1,
      "pmin": 0,
      "pmax": 36
    }
  ]
}
```

### Request fields

| Field | Type | Description |
|---|---|---|
| `load` | double | Electricity load to be supplied. |
| `fuels` | json_objetc | Fuel prices and wind availability. |
| `fuels.gas(euro/MWh)` | double | Gas price in euros per MWh. |
| `fuels.kerosine(euro/MWh)` | double | Kerosine price in euros per MWh. |
| `fuels.co2(euro/ton)` | double | CO₂ price in euros per ton. |
| `fuels.wind(%)` | double | Available wind percentage. |
| `powerplants` | array | List of available power plants. |
| `powerplants[].name` | string | Power plant name. |
| `powerplants[].type` | string | Power plant type: `gasfired`, `turbojet`, or `windturbine`. |
| `powerplants[].efficiency` | double | Power plant efficiency. |
| `powerplants[].pmin` | double | Minimum production capacity. |
| `powerplants[].pmax` | double | Maximum production capacity. |

The fields `merit`, `providedLoad`, `cost`, and `elegible` do not need to be included in the request.

## API endpoints

The API uses the `/api/v1` prefix.

### `POST /api/v1/powerplants`

Returns a list containing each power plant's name and allocated production.

Example response structure:

```json
[
  {
    "name": "windpark1",
    "p": 90.0
  },
  {
    "name": "gasfiredbig1",
    "p": 390.0
  }
]
```

The values above illustrate the response format; actual production values depend on the request.

### `POST /api/v1/powerplantsDetailed`

Returns a detailed production plan containing:

- `load`: requested load.
- `providedLoad`: total production allocated by the planner.
- `totalCost`: sum of the calculated production costs.
- `powerplants`: power plant details, including their calculated merit, allocated production, cost, and eligibility flag.

Example response structure:

```json
{
  "load": 480,
  "providedLoad": 480,
  "totalCost": 12345.67,
  "powerplants": [
    {
      "name": "windpark1",
      "type": "windturbine",
      "efficiency": 1,
      "pmin": 0,
      "pmax": 90,
      "merit": 0,
      "providedLoad": 90,
      "cost": 0,
      "elegible": true
    }
  ]
}
```

The values above are illustrative. The actual response contains the power plants processed for the submitted request.

## Input validation and errors

The API performs two levels of input validation.

### Schema validation

Pydantic checks that the request contains the expected fields and that values have the expected data types. Invalid request bodies are rejected by FastAPI before the endpoint logic runs.

### Data validation

`service/validation.py` checks the following rules:

- Requested load cannot be negative.
- Gas, kerosine, and CO₂ prices cannot be negative.
- Wind percentage must be between `0` and `100`.
- Power plant type must be one of:
  - `gasfired`
  - `turbojet`
  - `windturbine`
- Efficiency must be greater than `0` and no greater than `1`.
- `pmin` and `pmax` cannot be negative.
- `pmin` cannot be greater than `pmax`.

If one or more business rules fail, the API returns HTTP `422 Unprocessable Entity` with a response containing a message and the list of validation errors.

Example:

```json
{
  "detail": {
    "message": "Input validation failed",
    "errors": [
      "Load cannot be negative",
      "Wind percentage must be between 0 and 100"
    ]
  }
}
```

## Installation

### Prerequisites

- Python 3.10 or newer.
- pip.
- (Optional) Docker, if you want to run the containerized application.

Clone the repository and move into the project directory:

```bash
git clone <repository-url>
cd power-plant-api
```

Install the project and its dependencies:

```bash
pip install -e .
```

## Run locally

Start the API from the project root:

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8888
```

The API will be available at:

```text
http://127.0.0.1:8888
```

Use the interactive documentation to send requests and inspect responses:

```text
http://127.0.0.1:8888/docs
```

You can use other tools as Postman to make the calls.

## Run with Docker

Build the Docker image from the project root (the directory containing the `Dockerfile`):

```bash
docker build -t power-plant-api:1.0 .
```

Run a container and map port `8888` on the host to port `8888` in the container:

```bash
docker run -d \
  --name power-plant-api \
  -p 8888:8888 \
  power-plant-api:1.0
```

The API documentation will then be available at:

```text
http://localhost:8888/docs
```

Useful Docker commands:

```bash
# List running containers
docker ps

# View application logs
docker logs power-plant-api

# Stop the container
docker stop power-plant-api

# Start the container again
docker start power-plant-api

# Remove the container
docker rm -f power-plant-api
```

## Interactive API documentation

FastAPI automatically generates interactive Swagger documentation from the registered endpoints and Pydantic schemas.

When the application is running, open:

- Swagger UI: `http://localhost:8888/docs`
- ReDoc: `http://localhost:8888/redoc`
- OpenAPI schema: `http://localhost:8888/openapi.json`
