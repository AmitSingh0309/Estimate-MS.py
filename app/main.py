from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from enum import Enum
from dataclasses import dataclass
from typing import Optional

class PostType(Enum):
    ANGLE_75x75x6 = {"type": "angle", "dimensions": "75x75x6", "kg_per_meter": 6.8}
    ANGLE_65x65x6 = {"type": "angle", "dimensions": "65x65x6", "kg_per_meter": 5.9}
    PIPE_ROUND_75 = {"type": "round_pipe", "dimensions": "75mm", "kg_per_meter": 5.2}
    PIPE_SQUARE_75 = {"type": "square_pipe", "dimensions": "75x75", "kg_per_meter": 5.7}

class FrameType(Enum):
    ANGLE_25x25x3 = {"dimensions": "25x25x3", "kg_per_meter": 1.1}
    ANGLE_35x35x3 = {"dimensions": "35x35x3", "kg_per_meter": 1.6}

class MaterialCosts:
    def __init__(self):
        self.ms_rate_per_kg = 70
        self.fabrication_percentage = 0.20
        self.labor_percentage = 0.10

    def calculate_ms_weight(self, length, kg_per_meter):
        return length * kg_per_meter

@dataclass
class RetroAndPastingRates:
    substrate_rate: float = 70
    retro_reflective_rate: float = 80
    plotting_rate: float = 15
    printing_rate: float = 30
    labor_rate: float = 15
    wastage_percentage: float = 0.10

class MSStructure:
    def __init__(self):
        self.costs = MaterialCosts()
    
    def calculate_post_cost(self, post_type: PostType, length=3):
        kg_per_meter = post_type.value["kg_per_meter"]
        total_weight = self.costs.calculate_ms_weight(length, kg_per_meter)
        material_cost = total_weight * self.costs.ms_rate_per_kg
        return {
            'type': post_type.value["type"],
            'dimensions': post_type.value["dimensions"],
            'weight': total_weight,
            'cost': material_cost
        }
    
    def calculate_frame_cost(self, frame_type: FrameType = FrameType.ANGLE_25x25x3, length=3.200244):
        kg_per_meter = frame_type.value["kg_per_meter"]
        total_weight = self.costs.calculate_ms_weight(length, kg_per_meter)
        material_cost = total_weight * self.costs.ms_rate_per_kg
        return {
            'dimensions': frame_type.value["dimensions"],
            'weight': total_weight,
            'cost': material_cost
        }

class SignboardComponents:
    def __init__(self):
        self.rates = RetroAndPastingRates()
    
    def calculate_retro_pasting_cost(self, area: float, unit: str = "sq_ft"):
        substrate_cost = area * self.rates.substrate_rate
        retro_cost = area * self.rates.retro_reflective_rate
        plotting_cost = area * self.rates.plotting_rate
        printing_cost = area * self.rates.printing_rate
        labor_cost = area * self.rates.labor_rate
        
        subtotal = substrate_cost + retro_cost + plotting_cost + printing_cost + labor_cost
        wastage = subtotal * self.rates.wastage_percentage
        total = subtotal + wastage
        
        return {
            'substrate_cost': substrate_cost,
            'retro_reflective_cost': retro_cost,
            'plotting_cost': plotting_cost,
            'printing_cost': printing_cost,
            'labor_cost': labor_cost,
            'subtotal': subtotal,
            'wastage': wastage,
            'total': total,
            'area': area,
            'unit': unit
        }

class SignboardEstimator:
    def __init__(self):
        self.ms_structure = MSStructure()
        self.components = SignboardComponents()
    
    def calculate_total_estimate(self, 
                               post_type: PostType = PostType.ANGLE_75x75x6,
                               frame_type: FrameType = FrameType.ANGLE_25x25x3,
                               post_length: float = 3,
                               frame_length: float = 3.200244,
                               board_area: float = 4,
                               area_unit: str = "sq_ft"):
        ms_estimate = self.ms_structure.calculate_post_cost(post_type, post_length)
        frame = self.ms_structure.calculate_frame_cost(frame_type, frame_length)
        
        retro_estimate = self.components.calculate_retro_pasting_cost(board_area, area_unit)
        
        total_cost = ms_estimate['cost'] + frame['cost'] + retro_estimate['total']
        
        return {
            'ms_structure': {
                'post_details': ms_estimate,
                'frame_details': frame,
                'total_ms_cost': ms_estimate['cost'] + frame['cost']
            },
            'retro_pasting': retro_estimate,
            'grand_total': total_cost
        }

# FastAPI app setup
app = FastAPI(title="Signboard Estimator API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update this with your Bolt.new domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request validation
class EstimateRequest(BaseModel):
    post_type: str
    frame_type: str
    post_length: float
    frame_length: float
    board_area: float
    area_unit: str = "sq_ft"

@app.get("/")
async def root():
    return {"message": "Welcome to Signboard Estimator API"}

@app.post("/calculate-estimate")
async def calculate_estimate(request: EstimateRequest):
    try:
        estimator = SignboardEstimator()
        result = estimator.calculate_total_estimate(
            post_type=PostType[request.post_type],
            frame_type=FrameType[request.frame_type],
            post_length=request.post_length,
            frame_length=request.frame_length,
            board_area=request.board_area,
            area_unit=request.area_unit
        )
        return result
    except KeyError as e:
        return {"error": f"Invalid type provided: {str(e)}"}
    except Exception as e:
        return {"error": f"An error occurred: {str(e)}"}

@app.get("/post-types")
async def get_post_types():
    return {name: type.value for name, type in PostType.__members__.items()}

@app.get("/frame-types")
async def get_frame_types():
    return {name: type.value for name, type in FrameType.__members__.items()}