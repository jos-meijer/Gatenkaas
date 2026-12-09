from fastapi import HTTPException


def veldfout(status_code: int, veld: str, melding: str) -> HTTPException:
    return HTTPException(status_code=status_code, detail=[{"loc": ["body", veld], "msg": melding, "type": "veldfout"}])
