"""
Fleet API routes.
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_tenant
from app.schemas.fleet import (
    FleetCreate, FleetResponse, FleetUpdate, FleetListResponse,
    DriverCreate, DriverResponse, DriverUpdate, DriverListResponse,
    TruckCreate, TruckResponse, TruckUpdate, TruckListResponse,
    FleetScheduleResponse, FleetStatsResponse
)
from app.services.fleet_service import FleetService
from app.infrastructure.logging import get_logger

logger = get_logger()
router = APIRouter()


# Fleet endpoints
@router.post("/", response_model=FleetResponse)
async def create_fleet(
    fleet: FleetCreate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Create a new fleet."""
    try:
        fleet_service = FleetService(db, tenant_id)
        created_fleet = await fleet_service.create_fleet(fleet)
        
        logger.info("Fleet created", fleet_id=created_fleet.id, fleet_code=fleet.code)
        
        return FleetResponse.from_orm(created_fleet)
        
    except Exception as e:
        logger.error("Failed to create fleet", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create fleet")


@router.get("/", response_model=FleetListResponse)
async def list_fleets(
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=500, description="Number of fleets to return"),
    offset: int = Query(0, ge=0, description="Number of fleets to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """List fleets."""
    try:
        fleet_service = FleetService(db, tenant_id)
        
        fleets, total_count = await fleet_service.list_fleets(
            status=status,
            limit=limit,
            offset=offset
        )
        
        return FleetListResponse(
            fleets=[FleetResponse.from_orm(fleet) for fleet in fleets],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to list fleets", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list fleets")


@router.get("/{fleet_id}", response_model=FleetResponse)
async def get_fleet(
    fleet_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get fleet by ID."""
    try:
        fleet_service = FleetService(db, tenant_id)
        fleet = await fleet_service.get_fleet(fleet_id)
        
        if not fleet:
            raise HTTPException(status_code=404, detail="Fleet not found")
        
        return FleetResponse.from_orm(fleet)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get fleet", fleet_id=fleet_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get fleet")


@router.put("/{fleet_id}", response_model=FleetResponse)
async def update_fleet(
    fleet_id: str,
    fleet_update: FleetUpdate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Update fleet."""
    try:
        fleet_service = FleetService(db, tenant_id)
        updated_fleet = await fleet_service.update_fleet(fleet_id, fleet_update)
        
        if not updated_fleet:
            raise HTTPException(status_code=404, detail="Fleet not found")
        
        logger.info("Fleet updated", fleet_id=fleet_id)
        
        return FleetResponse.from_orm(updated_fleet)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update fleet", fleet_id=fleet_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update fleet")


# Driver endpoints
@router.post("/{fleet_id}/drivers", response_model=DriverResponse)
async def create_driver(
    fleet_id: str,
    driver: DriverCreate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Create a new driver."""
    try:
        fleet_service = FleetService(db, tenant_id)
        created_driver = await fleet_service.create_driver(fleet_id, driver)
        
        logger.info("Driver created", driver_id=created_driver.id, employee_id=driver.employee_id)
        
        return DriverResponse.from_orm(created_driver)
        
    except Exception as e:
        logger.error("Failed to create driver", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create driver")


@router.get("/{fleet_id}/drivers", response_model=DriverListResponse)
async def list_drivers(
    fleet_id: str,
    status: Optional[str] = Query(None, description="Filter by status"),
    available: Optional[bool] = Query(None, description="Filter by availability"),
    limit: int = Query(50, ge=1, le=500, description="Number of drivers to return"),
    offset: int = Query(0, ge=0, description="Number of drivers to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """List drivers for a fleet."""
    try:
        fleet_service = FleetService(db, tenant_id)
        
        drivers, total_count = await fleet_service.list_drivers(
            fleet_id=fleet_id,
            status=status,
            available=available,
            limit=limit,
            offset=offset
        )
        
        return DriverListResponse(
            drivers=[DriverResponse.from_orm(driver) for driver in drivers],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to list drivers", fleet_id=fleet_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list drivers")


@router.get("/{fleet_id}/drivers/{driver_id}", response_model=DriverResponse)
async def get_driver(
    fleet_id: str,
    driver_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get driver by ID."""
    try:
        fleet_service = FleetService(db, tenant_id)
        driver = await fleet_service.get_driver(fleet_id, driver_id)
        
        if not driver:
            raise HTTPException(status_code=404, detail="Driver not found")
        
        return DriverResponse.from_orm(driver)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get driver", driver_id=driver_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get driver")


@router.put("/{fleet_id}/drivers/{driver_id}", response_model=DriverResponse)
async def update_driver(
    fleet_id: str,
    driver_id: str,
    driver_update: DriverUpdate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Update driver."""
    try:
        fleet_service = FleetService(db, tenant_id)
        updated_driver = await fleet_service.update_driver(fleet_id, driver_id, driver_update)
        
        if not updated_driver:
            raise HTTPException(status_code=404, detail="Driver not found")
        
        logger.info("Driver updated", driver_id=driver_id)
        
        return DriverResponse.from_orm(updated_driver)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update driver", driver_id=driver_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update driver")


# Truck endpoints
@router.post("/{fleet_id}/trucks", response_model=TruckResponse)
async def create_truck(
    fleet_id: str,
    truck: TruckCreate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Create a new truck."""
    try:
        fleet_service = FleetService(db, tenant_id)
        created_truck = await fleet_service.create_truck(fleet_id, truck)
        
        logger.info("Truck created", truck_id=created_truck.id, unit_number=truck.unit_number)
        
        return TruckResponse.from_orm(created_truck)
        
    except Exception as e:
        logger.error("Failed to create truck", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create truck")


@router.get("/{fleet_id}/trucks", response_model=TruckListResponse)
async def list_trucks(
    fleet_id: str,
    status: Optional[str] = Query(None, description="Filter by status"),
    available: Optional[bool] = Query(None, description="Filter by availability"),
    truck_type: Optional[str] = Query(None, description="Filter by truck type"),
    limit: int = Query(50, ge=1, le=500, description="Number of trucks to return"),
    offset: int = Query(0, ge=0, description="Number of trucks to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """List trucks for a fleet."""
    try:
        fleet_service = FleetService(db, tenant_id)
        
        trucks, total_count = await fleet_service.list_trucks(
            fleet_id=fleet_id,
            status=status,
            available=available,
            truck_type=truck_type,
            limit=limit,
            offset=offset
        )
        
        return TruckListResponse(
            trucks=[TruckResponse.from_orm(truck) for truck in trucks],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to list trucks", fleet_id=fleet_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list trucks")


@router.get("/{fleet_id}/trucks/{truck_id}", response_model=TruckResponse)
async def get_truck(
    fleet_id: str,
    truck_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get truck by ID."""
    try:
        fleet_service = FleetService(db, tenant_id)
        truck = await fleet_service.get_truck(fleet_id, truck_id)
        
        if not truck:
            raise HTTPException(status_code=404, detail="Truck not found")
        
        return TruckResponse.from_orm(truck)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get truck", truck_id=truck_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get truck")


@router.put("/{fleet_id}/trucks/{truck_id}", response_model=TruckResponse)
async def update_truck(
    fleet_id: str,
    truck_id: str,
    truck_update: TruckUpdate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Update truck."""
    try:
        fleet_service = FleetService(db, tenant_id)
        updated_truck = await fleet_service.update_truck(fleet_id, truck_id, truck_update)
        
        if not updated_truck:
            raise HTTPException(status_code=404, detail="Truck not found")
        
        logger.info("Truck updated", truck_id=truck_id)
        
        return TruckResponse.from_orm(updated_truck)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update truck", truck_id=truck_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update truck")


# Fleet schedule and stats
@router.get("/{fleet_id}/schedule", response_model=FleetScheduleResponse)
async def get_fleet_schedule(
    fleet_id: str,
    from_date: Optional[datetime] = Query(None, description="Schedule from this date"),
    to_date: Optional[datetime] = Query(None, description="Schedule to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get fleet schedule."""
    try:
        fleet_service = FleetService(db, tenant_id)
        schedule = await fleet_service.get_fleet_schedule(fleet_id, from_date, to_date)
        
        return FleetScheduleResponse(
            fleet_id=fleet_id,
            schedule_items=schedule["schedule_items"],
            from_date=from_date,
            to_date=to_date
        )
        
    except Exception as e:
        logger.error("Failed to get fleet schedule", fleet_id=fleet_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get fleet schedule")


@router.get("/{fleet_id}/stats", response_model=FleetStatsResponse)
async def get_fleet_stats(
    fleet_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get fleet statistics."""
    try:
        fleet_service = FleetService(db, tenant_id)
        stats = await fleet_service.get_fleet_stats(fleet_id)
        
        return FleetStatsResponse(
            fleet_id=fleet_id,
            total_trucks=stats["total_trucks"],
            available_trucks=stats["available_trucks"],
            total_drivers=stats["total_drivers"],
            available_drivers=stats["available_drivers"],
            active_assignments=stats["active_assignments"],
            utilization_rate=stats["utilization_rate"],
            on_time_performance=stats["on_time_performance"]
        )
        
    except Exception as e:
        logger.error("Failed to get fleet stats", fleet_id=fleet_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get fleet stats")
