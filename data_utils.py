"""Data processing helpers for the London Fire Brigade animal rescues dashboard."""
from io import BytesIO
from pathlib import Path
import pandas as pd

SOURCE = 'https://data.london.gov.uk/dataset/animal-rescue-incidents-attended-by-lfb-2ogkn'


def load_csv(input_file) -> pd.DataFrame:
    """Accept a local filename, a byte buffer, or an uploaded CSV."""
    if isinstance(input_file, (str, Path)):
        data = Path(input_file).read_bytes()
    elif isinstance(input_file, bytes):
        data = input_file
    elif hasattr(input_file, 'getvalue'):
        data = input_file.getvalue()
    else:
        data = input_file.read()
    for encoding in ['utf-8-sig', 'cp1252', 'latin-1']:
        try:
            return pd.read_csv(BytesIO(data), encoding=encoding, low_memory=False)
        except UnicodeDecodeError:
            continue
    raise ValueError('Could not decode the CSV file.')


def prepare_data(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize standard published LFB animal rescue columns, preserve raw data."""
    df = df.copy()
    # Recognize minor differences in whitespace/case from published datasets.
    lut = {str(c).replace(' ', '').replace('_', '').lower(): c for c in df.columns}

    def get(*choices):
        for item in choices:
            key = item.replace(' ', '').replace('_', '').lower()
            if key in lut:
                return lut[key]
        return None

    date_col = get('DateTimeOfCall', 'DateOfCall', 'Date')
    year_col = get('CalYear', 'Year')
    animal_col = get('AnimalGroupParent', 'AnimalTypeGeneral', 'AnimalType')
    borough_col = get('Borough', 'BoroughName')
    lat_col = get('Latitude', 'Lat')
    lon_col = get('Longitude', 'Lon', 'Long')

    if not animal_col or not borough_col or not (date_col or year_col):
        raise ValueError('CSV structure differs from expected LFB format. Expected AnimalGroupParent, Borough and DateTimeOfCall/CalYear. Found: ' + ', '.join(map(str, df.columns)))

    df['animal'] = df[animal_col].astype('string').str.strip().fillna('Unknown').replace('', 'Unknown')
    df['borough'] = df[borough_col].astype('string').str.strip().fillna('Not recorded').replace('', 'Not recorded')
    if date_col:
        # The portfolio CSV contains ISO (YYYY-MM-DD) dates. Pandas' inferred
        # dayfirst=True format wrongly discarded many valid dates (days 13-31).
        # Parse ISO first, then support day-first dates from the original source.
        raw_dates = df[date_col]
        df['incident_date'] = pd.to_datetime(raw_dates, errors='coerce', format='ISO8601')
        missing_dates = df['incident_date'].isna() & raw_dates.notna()
        if missing_dates.any():
            df.loc[missing_dates, 'incident_date'] = pd.to_datetime(
                raw_dates.loc[missing_dates], errors='coerce', format='mixed', dayfirst=True
            )
    else:
        df['incident_date'] = pd.NaT
    df['year'] = df['incident_date'].dt.year.astype('Int64')
    if year_col:
        fallback = pd.to_numeric(df[year_col], errors='coerce').astype('Int64')
        df['year'] = df['year'].fillna(fallback)
    if lat_col and lon_col:
        df['latitude'] = pd.to_numeric(df[lat_col], errors='coerce')
        df['longitude'] = pd.to_numeric(df[lon_col], errors='coerce')
        # Bounds are deliberately broad around Greater London to catch invalid coordinates.
        valid = df['latitude'].between(50.7, 52.3) & df['longitude'].between(-1.3, 0.9)
        df.loc[~valid, ['latitude','longitude']] = float('nan')
    else:
        df['latitude'] = float('nan')
        df['longitude'] = float('nan')
    return df
