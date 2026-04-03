from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title='Weather API', description='Weather data with temperature index 0 to 10')

class WeatherData(BaseModel):
    city: str
    country: str
    temperature_index: int
    condition: str
    humidity: Optional[int] = None
    description: Optional[str] = None

INDEX_MEANING = {
    0:  'Freezing - below 0C',
    1:  'Very Cold - 0 to 5C',
    2:  'Cold - 5 to 10C',
    3:  'Cool - 10 to 15C',
    4:  'Mild - 15 to 20C',
    5:  'Comfortable - 20 to 25C',
    6:  'Warm - 25 to 28C',
    7:  'Hot - 28 to 32C',
    8:  'Very Hot - 32 to 37C',
    9:  'Extremely Hot - 37 to 42C',
    10: 'Dangerous Heat - above 42C'
}

weather_db = {}
id_counter = 1

def validate_index(index: int):
    if index < 0 or index > 10:
        raise HTTPException(status_code=400, detail='temperature_index must be between 0 and 10')

@app.post('/weather', status_code=201)
def add_weather(data: WeatherData):
    global id_counter
    validate_index(data.temperature_index)
    record = data.model_dump()
    record['id'] = id_counter
    record['index_meaning'] = INDEX_MEANING[data.temperature_index]
    weather_db[id_counter] = record
    id_counter += 1
    return record

@app.get('/weather')
def get_all_weather():
    return list(weather_db.values())

@app.get('/weather/{weather_id}')
def get_weather(weather_id: int):
    if weather_id not in weather_db:
        raise HTTPException(status_code=404, detail='Record not found')
    return weather_db[weather_id]

@app.get('/weather/city/{city_name}')
def get_by_city(city_name: str):
    results = [w for w in weather_db.values() if w['city'].lower() == city_name.lower()]
    if not results:
        raise HTTPException(status_code=404, detail=f'{city_name} not found')
    return results

@app.get('/weather/index/{index}')
def get_by_index(index: int):
    validate_index(index)
    results = [w for w in weather_db.values() if w['temperature_index'] == index]
    return {'index': index, 'meaning': INDEX_MEANING[index], 'cities': results}

@app.put('/weather/{weather_id}')
def update_weather(weather_id: int, data: WeatherData):
    if weather_id not in weather_db:
        raise HTTPException(status_code=404, detail='Record not found')
    validate_index(data.temperature_index)
    updated = data.model_dump()
    updated['id'] = weather_id
    updated['index_meaning'] = INDEX_MEANING[data.temperature_index]
    weather_db[weather_id] = updated
    return updated

@app.delete('/weather/{weather_id}')
def delete_weather(weather_id: int):
    if weather_id not in weather_db:
        raise HTTPException(status_code=404, detail='Record not found')
    deleted = weather_db.pop(weather_id)
    return {'message': 'Deleted successfully', 'record': deleted}

@app.get('/index-guide')
def index_guide():
    return {'description': 'Temperature index scale 0 to 10', 'scale': INDEX_MEANING}
