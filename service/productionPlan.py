
from schemas.request import *


def productionPlan(context: PowerContextRequest) -> list[PowerPlantOutputSchema]:
    
    computeMerit(context)
    outputContext: PowerContextRequest = getProductionPlan(context)

    outputProductionPlan = list(map(lambda x: PowerPlantOutputSchema(name = x.name, p = round(x.providedLoad, 1)), outputContext.powerplants))

    return outputProductionPlan


def productionPlanDetailed(context: PowerContextRequest) -> ProductionPlanResponseDetailed:

    computeMerit(context)
    pp: PowerContextRequest = getProductionPlan(context)

    outputProductionPlan = ProductionPlanResponseDetailed(
        load = context.load,
        providedLoad = sum(plant.providedLoad for plant in pp.powerplants),
        totalCost = round(sum(plant.cost for plant in pp.powerplants), 2),
        powerplants = pp.powerplants
    )

    return outputProductionPlan


def getProductionPlan(context: PowerContextRequest) -> list[PowerPlantSchema]:

    load = context.load
    outputContext = context.model_copy()
    outputContext.powerplants = sorted(outputContext.powerplants, key = lambda x: x.merit)
    maxProvidedLoad = sum(plant.pmax for plant in outputContext.powerplants)

    if maxProvidedLoad <= load:

        print("Total load cannot be provided with the available powerplants")

        for plant in outputContext.powerplants:
            plant.providedLoad = plant.pmax
            plant.cost = plant.pmax * plant.merit

    else:

        providedPower = 0
        cont = 0

        while providedPower < load and cont < len(outputContext.powerplants):

            print(f"Load provided: {providedPower}")

            powerPlant: PowerPlantSchema = outputContext.powerplants[cont]

            print(f"Powerplant considered: {powerPlant.name}, type: {powerPlant.plant_type}")

            if powerPlant.pmax + providedPower < load:
                providedPower += powerPlant.pmax
                powerPlant.providedLoad = powerPlant.pmax
                powerPlant.cost = powerPlant.providedLoad * powerPlant.merit
                cont += 1

            elif powerPlant.pmax + providedPower > load and powerPlant.pmin + providedPower <= load:
                powerPlant.providedLoad = load - providedPower
                powerPlant.cost = powerPlant.providedLoad * powerPlant.merit
                break

            elif powerPlant.pmax + providedPower > load and powerPlant.pmin + providedPower > load:

                try:
                    prevPowerPlant = outputContext.powerplants[cont-1]
                except IndexError: 
                    powerPlant.elegible = False
                    cont += 1
                    pass
                
                powerDebt = prevPowerPlant.pmax - (providedPower - (load - powerPlant.pmin))

                if powerDebt < prevPowerPlant.pmin or not prevPowerPlant.elegible:
                    powerPlant.elegible = False
                    cont += 1
                    pass
                else:
                    prevPowerPlant.providedLoad = powerDebt
                    prevPowerPlant.cost = prevPowerPlant.providedLoad * prevPowerPlant.merit
                    powerPlant.providedLoad = powerPlant.pmin
                    powerPlant.cost = powerPlant.providedLoad * powerPlant.merit
                    break

    return outputContext
            

def computeMerit(powerContext: PowerContextRequest):
    for powerPlant in powerContext.powerplants:
        match powerPlant.plant_type:
            case "gasfired":
                powerPlant.merit = round(1/powerPlant.efficiency * powerContext.fuels.gas + 0.3 * powerContext.fuels.co2, 3)
            case "turbojet":
                powerPlant.merit = round(1/powerPlant.efficiency * powerContext.fuels.kerosine, 3)
            case "windturbine":
                powerPlant.merit = 0
                powerWindCalculation(powerPlant, powerContext.fuels.wind)


def powerWindCalculation(powerplant: PowerPlantSchema, wind: float):
    powerplant.pmin = powerplant.pmin * wind/100
    powerplant.pmax = powerplant.pmax * wind/100