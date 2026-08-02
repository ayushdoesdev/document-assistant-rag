from pydantic import BaseModel, validator

class User(BaseModel):
    name: str

    @validator("name")
    def validate_name(cls, value):
        return value

import numpy as np

arr = np.array([1, 2, 3], dtype=np.float)
