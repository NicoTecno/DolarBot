import requests
from bs4 import BeautifulSoup

def obtener_dolar_bna():
    """Realiza web scraping del sitio del BNA para obtener la cotizacion del dolar"""
    url = "https://www.bna.com.ar/Personas"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        table = soup.find('table', {'class': 'table cotizacion'})
        if table:
            for row in table.find('tbody').find_all('tr'):
                cols = row.find_all('td')
                if len(cols) >= 3 and "Dolar" in cols[0].text:
                    compra = cols[1].text.strip()
                    venta = cols[2].text.strip()
                    # Convertimos de formato europeo "1000,50" a float "1000.50"
                    compra_f = float(compra.replace(',', '.'))
                    venta_f = float(venta.replace(',', '.'))
                    return {"compra": compra_f, "venta": venta_f, "fuente": "BNA"}
    except Exception as e:
        print(f"Error parseando BNA: {e}")
        
    return None

def obtener_dolar_api():
    """Obtiene el dolar oficial usando DolarAPI"""
    url = "https://dolarapi.com/v1/dolares/oficial"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return {
            "compra": float(data['compra']),
            "venta": float(data['venta']),
            "fuente": "DolarAPI"
        }
    except Exception as e:
        print(f"Error accediendo a DolarAPI: {e}")
    return None

def obtener_cotizaciones():
    """Devuelve diccionario con ambas cotizaciones"""
    return {
        "bna": obtener_dolar_bna(),
        "api": obtener_dolar_api()
    }
