# api/routes.py

from fastapi import APIRouter, HTTPException
from schemas.request import PowerContextRequest
from service.productionPlan import productionPlan, productionPlanDetailed
from service.validation import validateRequest

router = APIRouter()

@router.post("/powerplants")
def get_load(request: PowerContextRequest):

    try:
        validateRequest(request)
        return productionPlan(request)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Input validation failed",
                "errors": error.args[0]
            }
        )

@router.post("/powerplantsDetailed")
def get_load(request: PowerContextRequest):

    try:
            validateRequest(request)
            return productionPlanDetailed(request)
    
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Input validation failed",
                "errors": error.args[0]
            }
        )