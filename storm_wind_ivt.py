"""Storm-level cloud-top wind direction and IVT summaries for CTGC notebooks."""

import numpy as np
import pandas as pd

SECTORS = (('SW', 202.0, 247.0), ('W', 247.0, 292.0), ('NW', 292.0, 338.0))


def summarize_storm_wind_ivt(minutes, storms, *, sounding_window_hours=3.0,
                             min_cloudy_minutes=10, min_direction_resultant=0.20):
    """Return one row per storm, using paired wind and IVT from one profile source.

    The circular mean of cloud-top meteorological wind-from direction defines the
    storm sector. Storm IVT is the median of valid cloudy-minute IVT magnitudes.
    """
    required_minutes = {'storm_id', 'has_cloud'}
    for source in ('radiosonde', 'hrrr'):
        required_minutes.update({f'{source}_wind_cloud_top_direction_deg',
                                 f'{source}_ivt_magnitude_kg_m_s',
                                 f'{source}_wind_ivt_time_offset_hours'})
    missing = required_minutes.difference(minutes.columns)
    if missing:
        raise ValueError(f'Missing one-minute wind/IVT columns: {sorted(missing)}. '
                         'Rerun the CTGC time-comparison cell in 00_ANALYZE_CTGC_detection1.ipynb.')
    needed_storms = {'storm_id', 'contains_ctgc', 'start_utc', 'end_utc'}
    missing = needed_storms.difference(storms.columns)
    if missing:
        raise ValueError(f'Missing storm columns: {sorted(missing)}')
    data = minutes.loc[minutes.has_cloud.eq(True) & minutes.storm_id.notna()].copy()
    data['storm_id'] = pd.to_numeric(data.storm_id, errors='coerce').astype(int)
    for source in ('radiosonde', 'hrrr'):
        for suffix in ('wind_cloud_top_direction_deg', 'ivt_magnitude_kg_m_s',
                       'wind_ivt_time_offset_hours'):
            name = f'{source}_{suffix}'
            data[name] = pd.to_numeric(data[name], errors='coerce')
    sonde_ok = (data.radiosonde_wind_ivt_time_offset_hours.abs().le(sounding_window_hours)
                & data.radiosonde_wind_cloud_top_direction_deg.notna()
                & data.radiosonde_ivt_magnitude_kg_m_s.ge(0))
    hrrr_ok = (data.hrrr_wind_cloud_top_direction_deg.notna()
               & data.hrrr_ivt_magnitude_kg_m_s.ge(0))
    data['selected_source'] = np.select([sonde_ok, hrrr_ok], ['radiosonde', 'hrrr'], default='')
    wind_angle = np.where(sonde_ok, data.radiosonde_wind_cloud_top_direction_deg,
                          np.where(hrrr_ok, data.hrrr_wind_cloud_top_direction_deg, np.nan))
    data['wind_from_deg'] = np.nan
    finite_angle = np.isfinite(wind_angle)
    data.loc[finite_angle, 'wind_from_deg'] = np.mod(wind_angle[finite_angle], 360)
    data['ivt_kg_m_s'] = np.where(sonde_ok, data.radiosonde_ivt_magnitude_kg_m_s,
                                  np.where(hrrr_ok, data.hrrr_ivt_magnitude_kg_m_s, np.nan))
    summaries = []
    for storm_id, group in data.groupby('storm_id', sort=False):
        valid = group.loc[group.wind_from_deg.notna() & group.ivt_kg_m_s.notna()]
        if valid.empty:
            continue
        angles = np.deg2rad(valid.wind_from_deg.to_numpy(float))
        east, north = np.sin(angles).mean(), np.cos(angles).mean()
        summaries.append({'storm_id': storm_id, 'valid_cloudy_minutes': len(valid),
            'direction_resultant': float(np.hypot(east, north)),
            'storm_wind_from_deg': float(np.degrees(np.arctan2(east, north)) % 360),
            'storm_median_ivt_kg_m_s': float(valid.ivt_kg_m_s.median()),
            'radiosonde_minutes': int(valid.selected_source.eq('radiosonde').sum()),
            'hrrr_minutes': int(valid.selected_source.eq('hrrr').sum())})
    summary = pd.DataFrame(summaries, columns=['storm_id', 'valid_cloudy_minutes',
        'direction_resultant', 'storm_wind_from_deg', 'storm_median_ivt_kg_m_s',
        'radiosonde_minutes', 'hrrr_minutes'])
    result = storms[['storm_id', 'contains_ctgc', 'start_utc', 'end_utc']].copy()
    result = result.merge(summary, on='storm_id', how='left', validate='one_to_one')
    result['contains_ctgc'] = result.contains_ctgc.astype('string').str.lower().isin(
        ['true', '1', 'yes'])
    result['sector'] = 'Outside sectors / unavailable'
    eligible = (result.valid_cloudy_minutes.ge(min_cloudy_minutes)
                & result.direction_resultant.ge(min_direction_resultant))
    for name, lower, upper in SECTORS:
        result.loc[eligible & result.storm_wind_from_deg.ge(lower)
                   & result.storm_wind_from_deg.lt(upper), 'sector'] = name
    return result
