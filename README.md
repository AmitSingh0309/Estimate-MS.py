# Signboard Estimator API

A FastAPI-based backend service for calculating cost estimates of road safety signboards, including MS structure work and retro-reflective components.

## Features

- Calculate MS structure costs (posts and frames)
- Multiple post types supported:
  - Angle 75x75x6mm
  - Angle 65x65x6mm
  - Round Pipe 75mm
  - Square Pipe 75x75mm
- Frame calculations with different angle sizes
- Retro-reflective and pasting work estimates
- Complete cost breakdown including:
  - Material costs
  - Fabrication charges
  - Labor costs
  - Wastage calculations

## Tech Stack

- Python 3.x
- FastAPI
- Pydantic
- Uvicorn

## Installation

1. Clone the repository:
```bash
git clone https://github.com/AmitSingh0309/Estimate-MS.py.git
cd Estimate-MS.py
```

2. Create and activate virtual environment:
```bash
python -m venv venv
.\venv\Scripts\Activate  # Windows
source venv/bin/activate # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the FastAPI server:
```bash
uvicorn app.main:app --reload
```

The API will be available at:
- API Documentation: http://localhost:8000/docs
- Alternative Documentation: http://localhost:8000/redoc

## API Endpoints

- `GET /`: Welcome message
- `GET /post-types`: List available post types
- `GET /frame-types`: List available frame types
- `POST /calculate-estimate`: Calculate complete estimate

### Example Request

```json
{
    "post_type": "ANGLE_75x75x6",
    "frame_type": "ANGLE_25x25x3",
    "post_length": 3,
    "frame_length": 3.2,
    "board_area": 4,
    "area_unit": "sq_ft"
}
```

## Frontend Integration

This backend is designed to work with a Bolt.new frontend interface. CORS is configured to allow cross-origin requests.

## License

[MIT License](LICENSE)

## Author

AmitSingh0309