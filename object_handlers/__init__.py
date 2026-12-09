# System objects
from .object_handler import ObjectHandler
from .camera_handler import CameraHandler

# Dinosaurs
from .dinosaur_handler import DinosaurHandler
from .trex_handler import TRexHandler
from .trex_new_handler import TRexNewHandler
from .austroraptor_handler import AustroraptorHandler
from .velociraptor_handler import VelociraptorHandler
from .pterodactyl_handler import PterodactylHandler
from .triceratops_handler import TriceratopsHandler
from .allosaurus_handler import AllosaurusHandler
from .snek_handler import SnekHandler
from .zephyrosaurus_handler import ZephyrosaurusHandler
from .zombiesaurus_handler import ZombiesaurusHandler
from .stegosaurus_handler import StegosaurusHandler

# Human NPCs
from .scientist_handler import ScientistHandler
from .soldier_handler import SoldierHandler
from .helicopter_handler import HelicopterHandler
from .jeep_handler import JeepHandler

# Environment
from .obstacle_handler import ObstacleHandler
from .poo_handler import PooHandler
from .explosion_handler import ExplosionHandler
from .flattened_object_handler import FlattenedObjectHandler
from .skeleton_handler import SkeletonHandler
from .cave_bones_handler import CaveBonesHandler
from .geyser_handler import GeyserHandler
from .falling_stalactite_handler import FallingStalactiteHandler
from .skyscrapper_handler import SkyscraperHandler
from .human_base_background_handler import HumanBaseBackgroundHandler
from .human_base_foreground_handler import HumanBaseForegroundHandler
from .land_mine_handler import LandMineHandler
from .tesla_handler import TeslaHandler
from .lighting_handler import LightingHandler
from .missile_silo_handler import MissileSiloHandler
from .missile_handler import MissileHandler
from .bomb_handler import BombHandler
from .bullet_handler import BulletHandler
from .tumbleweed_handler import TumbleweedHandler
from .tornado_handler import TornadoHandler
from .volcano_handler import VolcanoHandler
from .lava_handler import LavaHandler
from .ash_cloud_handler import AshCloudHandler
from .volcano_activator_handler import VolcanoActivatorHandler

# GUI
from .gui.health_meter_handler import HealthMeterHandler
from .gui.poo_handler import PooMeterHandler
from .gui.pause_menu_handler import PauseMenuHandler

# CLASSES MADE WITH multitool.py
from .edmontosaurus_handler import EdmontosaurusHandler
# <The next generated class will be here>

object_handlers: dict[str, type[ObjectHandler]] = {
    handler_class.__name__: handler_class for handler_class in ObjectHandler.__subclasses__()
}
