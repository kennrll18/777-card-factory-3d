"""
Parametric architectural configuration for the 777 Card Factory 3D Blender scene.
All blueprint measurements are defined in FEET and converted cleanly to METERS
(1 ft = 0.3048 m) so Blender physical lighting, lenses, and furniture match real scale.

Coordinate system (matches the uploaded blueprint):
  +X : West -> East (Left wing 0..14 ft | Lobby 14..30 ft | Backroom 14..28 ft)
  +Y : South -> North (Storefront Y=0 -> Lobby/Lounge Y=0..20 -> Back/Tournament Y=20..60)
  +Z : Floor level (0.0 m) upward (Ceiling ~10.3 ft / 3.15 m)
"""

from dataclasses import dataclass
from typing import Tuple

FT = 0.3048  # exact meters per foot


@dataclass
class StoreConfig:
    # --- Overall footprint in feet (from blueprint) ---
    left_wing_w_ft: float = 14.0        # Lounge + Tournament width
    lobby_w_ft: float = 16.0            # Lobby width (14 + 16 = 30 ft total front width)
    backroom_w_ft: float = 14.0         # Backroom width (X = 14..28 ft, Garage door = 14 ft)
    front_depth_ft: float = 20.0        # Lobby & Lounge depth
    total_depth_ft: float = 60.0        # Left wing & Backroom total depth
    lounge_stub_ft: float = 5.0         # Blueprint "5" wall stub before Lobby<->Lounge doorway
    lounge_door_w_ft: float = 5.0       # Open doorway with noren curtain between Lobby & Lounge
    partition_y_ft: float = 40.0        # Green PARTITION line splitting back room (20..40 / 40..60)

    # --- Bathroom (BR) tucked behind Lobby/Lounge junction ---
    br_w_ft: float = 5.0                # X = 14..19 ft
    br_d_ft: float = 6.0                # Y = 20..26 ft

    # --- Vertical heights (meters) ---
    ceiling_h: float = 3.15             # ~10.3 ft drop ceiling
    soffit_h: float = 2.72              # Lowered taupe soffit above Reception & Shanks
    parapet_h: float = 5.20             # Exterior terracotta strip-mall parapet height
    ext_wall_t: float = 0.22            # Exterior wall thickness
    int_wall_t: float = 0.14            # Interior partition wall thickness
    slab_t: float = 0.12                # Floor slab thickness

    # --- Derived dimensions in meters ---
    @property
    def x_div(self) -> float:
        return self.left_wing_w_ft * FT  # 4.2672 m

    @property
    def x_back_east(self) -> float:
        return (self.left_wing_w_ft + self.backroom_w_ft) * FT  # 8.5344 m (28 ft)

    @property
    def x_lobby_east(self) -> float:
        return (self.left_wing_w_ft + self.lobby_w_ft) * FT  # 9.1440 m (30 ft)

    @property
    def y_front_end(self) -> float:
        return self.front_depth_ft * FT  # 6.0960 m (20 ft)

    @property
    def y_partition(self) -> float:
        return self.partition_y_ft * FT  # 12.1920 m (40 ft)

    @property
    def y_back(self) -> float:
        return self.total_depth_ft * FT  # 18.2880 m (60 ft)

    @property
    def br_bounds(self) -> Tuple[float, float, float, float]:
        """(x0, y0, x1, y1) of Bathroom BR in meters."""
        x0 = self.x_div
        y0 = self.y_front_end
        return (x0, y0, x0 + self.br_w_ft * FT, y0 + self.br_d_ft * FT)


DEFAULT_CONFIG = StoreConfig()
