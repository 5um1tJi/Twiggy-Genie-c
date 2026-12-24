
from pydantic import BaseModel, ConfigDict, Field


class MCPInputBase(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SearchRestaurantsInput(MCPInputBase):
    city: str | None = None
    cuisine: str | None = None
    min_rating: float | None = Field(default=None, ge=0, le=5)
    open_only: bool = False


class GetMenuInput(MCPInputBase):
    restaurant_id: str = Field(min_length=1)


class AddToCartInput(MCPInputBase):
    menu_item_id: str = Field(min_length=1)
    quantity: int = Field(default=1, ge=1, le=99)


class ViewCartInput(MCPInputBase):
    pass


class PreviewOrderInput(MCPInputBase):
    pass


class PlaceOrderInput(MCPInputBase):
    confirmation_id: str = Field(min_length=1)
    high_value_confirmed: bool = False


class TrackOrderInput(MCPInputBase):
    order_id: str = Field(min_length=1)


class CancelOrderInput(MCPInputBase):
    order_id: str = Field(min_length=1)
