python
import folium
import pandas as pd
from geopy.geocoders import Nominatim
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_graph(city_name=None, all_cities=False):
    """
    Создает карту с отмеченными городами
    
    Args:
        city_name (str): Название города для отметки (если указан)
        all_cities (bool): Отметить все города из файла
    
    Returns:
        folium.Map: Объект карты
    """
    try:
        # Создаем базовую карту с центром в Европе
        m = folium.Map(location=[50.0, 10.0], zoom_start=4)
        
        # Инициализируем геокодер
        geolocator = Nominatim(user_agent="city_map_bot")
        
        if all_cities:
            # Загружаем данные о городах из CSV файла
            try:
                cities_df = pd.read_csv('cities.csv')
                logger.info(f"Загружено {len(cities_df)} городов из файла")
                
                for _, row in cities_df.iterrows():
                    city = row['city']
                    try:
                        location = geolocator.geocode(city)
                        if location:
                            folium.Marker(
                                [location.latitude, location.longitude],
                                popup=city,
                                tooltip=city,
                                icon=folium.Icon(color='blue', icon='city')
                            ).add_to(m)
                            logger.info(f"Добавлен город: {city}")
                        else:
                            logger.warning(f"Не удалось найти координаты для города: {city}")
                    except Exception as e:
                        logger.error(f"Ошибка при обработке города {city}: {e}")
                        
            except FileNotFoundError:
                logger.error("Файл cities.csv не найден")
                return m
            except Exception as e:
                logger.error(f"Ошибка при чтении файла cities.csv: {e}")
                return m
        
        elif city_name:
            # Отмечаем конкретный город
            try:
                location = geolocator.geocode(city_name)
                if location:
                    # Центрируем карту на найденном городе
                    m = folium.Map(
                        location=[location.latitude, location.longitude], 
                        zoom_start=10
                    )
                    
                    folium.Marker(
                        [location.latitude, location.longitude],
                        popup=city_name,
                        tooltip=city_name,
                        icon=folium.Icon(color='red', icon='star')
                    ).add_to(m)
                    
                    logger.info(f"Добавлен город: {city_name}")
                else:
                    logger.warning(f"Город '{city_name}' не найден")
                    
            except Exception as e:
                logger.error(f"Ошибка при поиске города {city_name}: {e}")
        
        return m
        
    except Exception as e:
        logger.error(f"Критическая ошибка при создании карты: {e}")
        # Возвращаем пустую карту в случае ошибки
        return folium.Map(location=[50.0, 10.0], zoom_start=4)

def save_map(m, filename='map.html'):
    """
    Сохраняет карту в HTML файл
    
    Args:
        m (folium.Map): Объект карты
        filename (str): Имя файла для сохранения
    
    Returns:
        str: Путь к сохраненному файлу
    """
    try:
        m.save(filename)
        logger.info(f"Карта сохранена как {filename}")
        return filename
    except Exception as e:
        logger.error(f"Ошибка при сохранении карты: {e}")
        return None

def get_city_coordinates(city_name):
    """
    Получает координаты города
    
    Args:
        city_name (str): Название города
    
    Returns:
        tuple: (latitude, longitude) или None если город не найден
    """
    try:
        geolocator = Nominatim(user_agent="city_map_bot")
        location = geolocator.geocode(city_name)
        if location:
            return (location.latitude, location.longitude)
        return None
    except Exception as e:
        logger.error(f"Ошибка при получении координат города {city_name}: {e}")
        return None