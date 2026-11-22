
ALLOWED_PLANT_TYPES = {
    "gasfired",
    "turbojet",
    "windturbine"
}


def validateRequest(request):

    errors = []

    # 1. Validate load
    if request.load < 0:
        errors.append("Load cannot be negative")

    # 2. Validate fuel prices
    fuels = request.fuels

    if fuels.gas < 0:
        errors.append("Gas price cannot be negative")

    if fuels.kerosine < 0:
        errors.append("Kerosine price cannot be negative")

    if fuels.co2 < 0:
        errors.append("CO2 price cannot be negative")

    if not 0 <= fuels.wind <= 100:
        errors.append("Wind percentage must be between 0 and 100")

    # 3. Validate power plants
    for plant in request.powerplants:

        if plant.plant_type not in ALLOWED_PLANT_TYPES:
            errors.append(
                f"Invalid plant type '{plant.plant_type}' for powerplant '{plant.name}'"
            )

        if not 0 < plant.efficiency <= 1:
            errors.append(
                f"Invalid efficiency for powerplant '{plant.name}'"
            )

        if plant.pmin < 0:
            errors.append(
                f"pmin cannot be negative for powerplant '{plant.name}'"
            )

        if plant.pmax < 0:
            errors.append(
                f"pmax cannot be negative for powerplant '{plant.name}'"
            )

        if plant.pmin > plant.pmax:
            errors.append(
                f"pmin cannot be greater than pmax for powerplant '{plant.name}'"
            )

    if errors:
        raise ValueError(errors)
    else:
        print("No error found in the payload")
