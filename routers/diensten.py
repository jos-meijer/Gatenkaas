from fastapi import APIRouter, HTTPException, Response, status

from database import DbSession
from inroosteren import haal_van_dienst, zet_op_dienst
from regels.diensten import DIENSTEN, Dienst, dienst_met_id
from regels.exporteren import rooster_als_csv
from regels.indeling import indeling, voorstel
from routers.rooster import huidig_rooster
from routers.vrijwilligers import alle_vrijwilligers
from schemas import DienstResponse, Indeling, InroosteringCreate, InroosteringResponse

router = APIRouter()


def dienst_of_404(dienst_id: str) -> Dienst:
    dienst = dienst_met_id(dienst_id)
    if not dienst:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dienst niet gevonden")
    return dienst


@router.get("", response_model=list[DienstResponse])
async def diensten_ophalen():
    return DIENSTEN


@router.get("/voorstel", response_model=list[InroosteringResponse])
async def voorstel_ophalen(db: DbSession):
    return [
        InroosteringResponse(
            dienst_id=dienst.id,
            dienst=dienst.naam,
            vrijwilliger_id=vrijwilliger.id,
            vrijwilliger=vrijwilliger.naam,
        )
        for dienst, vrijwilliger in voorstel(await alle_vrijwilligers(db), await huidig_rooster(db))
    ]


@router.get("/export", response_class=Response)
async def rooster_exporteren(db: DbSession):
    vrijwilligers = {vrijwilliger.id: vrijwilliger for vrijwilliger in await alle_vrijwilligers(db)}
    return Response(
        rooster_als_csv(await huidig_rooster(db), vrijwilligers),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="rooster.csv"'},
    )


@router.get("/{dienst_id}/indeling", response_model=list[Indeling])
async def indeling_ophalen(dienst_id: str, db: DbSession):
    dienst = dienst_of_404(dienst_id)
    return indeling(dienst, await alle_vrijwilligers(db), await huidig_rooster(db))


@router.post("/{dienst_id}/inroosteringen", response_model=InroosteringResponse, status_code=status.HTTP_201_CREATED)
async def inroosteren(dienst_id: str, inroostering: InroosteringCreate, db: DbSession):
    dienst = dienst_of_404(dienst_id)
    vrijwilliger = await zet_op_dienst(db, dienst, inroostering.vrijwilliger_id)
    return InroosteringResponse(
        dienst_id=dienst.id,
        dienst=dienst.naam,
        vrijwilliger_id=vrijwilliger.id,
        vrijwilliger=vrijwilliger.naam,
    )


@router.delete("/{dienst_id}/inroosteringen/{vrijwilliger_id}", status_code=status.HTTP_204_NO_CONTENT)
async def van_dienst_halen(dienst_id: str, vrijwilliger_id: int, db: DbSession):
    await haal_van_dienst(db, dienst_of_404(dienst_id), vrijwilliger_id)
