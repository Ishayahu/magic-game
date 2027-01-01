from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, Response

from fastapi.responses import FileResponse

from pydantic import BaseModel, Field
from game.executor import execute
from game.objects import Mage
from game.scenario import create_world, create_player
from web.serialization import serialize_object


app = FastAPI()
world = create_world()


async def get_player_id(request: Request, response: Response):
    try:
        player_id = int(request.cookies.get("player_id", ""))
    except ValueError:
        player_id = None

    if player_id is not None and world.get_object(player_id) is not None:
        return player_id

    player_id = create_player(world)
    response.set_cookie("player_id", str(player_id), httponly=True)
    return player_id


PlayerID = Annotated[int, Depends(get_player_id)]


def get_state(player_id):
    return {
        "player_id": player_id,
        "objects": [
            serialize_object(obj)
            for obj in world.get_visible_objects(player_id)
        ],
    }


@app.get("/state")
async def state(player_id: PlayerID):
    return get_state(player_id)


class CastRequest(BaseModel):
    code: str
    budget: float = Field(ge=0, allow_inf_nan=False)


@app.post("/cast")
async def cast(payload: CastRequest, player_id: PlayerID):
    # Только локальный доверенный прототип: произвольный Python не изолирован.
    actor = world.get_object(player_id)
    if not isinstance(actor, Mage):
        raise HTTPException(status_code=403, detail="Mage required")
    execute(payload.code, actor, world, payload.budget)
    return get_state(player_id)


@app.post("/tick")
async def tick(player_id: PlayerID):
    world.next_tick()
    return get_state(player_id)


async def require_admin(player_id: PlayerID):
    # До согласования политики полномочий сброс закрыт.
    raise HTTPException(status_code=403, detail="Reset permission not configured")


AdminID = Annotated[int, Depends(require_admin)]


@app.post("/reset")
async def reset(player_id: AdminID, response: Response):
    global world
    world = create_world()
    player_id = create_player(world)
    response.set_cookie("player_id", str(player_id), httponly=True)
    return get_state(player_id)


@app.get("/")
async def index():
    return FileResponse(Path(__file__).parent / "web" / "index.html")
