from fastapi import APIRouter, Depends
from api.dependencies import get_dependencies, Dependencies
from api.models.schemas import RunSQLQueryRequest, RunSQLQueryResponse
from backend.services.sql_queries_service import active_sql_queries, discard_sql_queries, run_sql_query, setup_sql_queries, submit_sql_queries

router = APIRouter(prefix="", tags=["SQL Queries"])

@router.post("/setup_sql_queries")
def setup( dependencies: Dependencies = Depends(get_dependencies) ):
    return setup_sql_queries( dependencies )

@router.get("/active_sql_queries")
def active( dependencies: Dependencies = Depends(get_dependencies) ):
    return active_sql_queries( dependencies )

@router.delete("/discard_sql_queries")
def discard( dependencies: Dependencies = Depends(get_dependencies) ):
    return discard_sql_queries( dependencies )   

@router.post("/run_sql_query", response_model=RunSQLQueryResponse)
def run_q( queryRequest : RunSQLQueryRequest , dependencies: Dependencies = Depends(get_dependencies)  ):
    return run_sql_query( dependencies, queryRequest.query )

@router.post("/submit_sql_queries")
def sumbit( dependencies: Dependencies = Depends(get_dependencies) ):
    return submit_sql_queries(dependencies)
    