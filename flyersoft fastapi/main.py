from typing import List

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

app = FastAPI()

SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


class User:
    def __init__(self, username: str, role: str = "user"):
        self.username = username
        self.role = role


async def get_current_user(token: str = Depends(oauth2_scheme)):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")
        role = payload.get("role")

        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )

        return User(
            username=username,
            role=role
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )


class RoleChecker:

    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    async def __call__(
        self,
        current_user: User = Depends(get_current_user)
    ):

        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to access this resource"
            )

        return current_user


admin_checker = RoleChecker(["admin"])

user_checker = RoleChecker(["user", "admin"])


@app.get("/profile")
async def profile(
    current_user: User = Depends(user_checker)
):

    return {
        "message": "Welcome to your profile",
        "username": current_user.username,
        "role": current_user.role
    }


@app.delete(
    "/users/{user_id}",
    dependencies=[Depends(admin_checker)]
)
async def delete_user(user_id: int):

    return {
        "message": f"User {user_id} deleted successfully"
    }


@app.get(
    "/admin",
    dependencies=[Depends(admin_checker)]
)
async def admin_dashboard():

    return {
        "message": "Welcome Admin"
    }