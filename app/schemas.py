from pydantic import BaseModel, Field



class InstaRequest(BaseModel):
    username: str = Field(description="The girl's Instagram nickname (for example, @marina_inst)")


class StreamRequest(BaseModel):
    show_title: str = Field(description="Series title to check availability")