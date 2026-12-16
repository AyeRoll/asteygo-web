from fastapi import APIRouter

from app.engine.solver import solve
from app.schemas.optimization import OptimizationRequest, OptimizationResultRead

router = APIRouter()


@router.post("/solve", response_model=OptimizationResultRead)
def solve_group_trip(problem: OptimizationRequest):
    """Optimize a shared destination/date and per-traveler lodging and transport plan."""
    result = solve(problem.to_domain())
    return OptimizationResultRead.from_result(result)
