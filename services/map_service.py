import folium

def gpx_to_map(gpx, center=None):
    points = []
    for track in gpx.tracks:
        for segment in track.segments:
            for p in segment.points:
                points.append((p.latitude, p.longitude))

    if not points:
        raise ValueError("GPX has no points")
    
    center = center or points[0]
    m = folium.Map(location=center, zoom_start=13)
    folium.PolyLine(points, color="blue", weight=4).add_to(m)
    return m

