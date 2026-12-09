import xml.etree.ElementTree as ET
import os

osm_file = 'map.osm'
poly_file = 'buildings.poly.xml'

print(f"Parsing {osm_file} for building descriptions...")
tree_osm = ET.parse(osm_file)
root_osm = tree_osm.getroot()

way_names = {}
for way in root_osm.findall('way'):
    way_id = way.get('id')
    
    tags = {tag.get('k'): tag.get('v') for tag in way.findall('tag')}
    
    # Is it a building?
    if 'building' in tags:
        # Determine best name
        if 'name' in tags:
            label = tags['name']
        elif 'brand' in tags:
            label = tags['brand']
        elif 'amenity' in tags:
            label = tags['amenity'].replace('_', ' ').title()
        elif 'shop' in tags:
            label = tags['shop'].replace('_', ' ').title() + " Shop"
        elif 'leisure' in tags:
            label = tags['leisure'].replace('_', ' ').title()
        elif tags['building'] not in ['yes', 'unknown']:
            label = tags['building'].replace('_', ' ').title()
        else:
            label = "Building" # Generic fallback
            
        # SUMO XML schema doesn't allow spaces, commas, quotes, pipes, or semicolons in the 'name' attribute
        label = label.replace(' ', '_').replace('\t', '_').replace('\n', '_')
        label = label.replace('|', '_').replace('\\', '_').replace(';', '_')
        label = label.replace(',', '_').replace("'", "")
            
        way_names[way_id] = label

print(f"Found {len(way_names)} buildings to label.")

print(f"Applying names to {poly_file}...")
tree_poly = ET.parse(poly_file)
root_poly = tree_poly.getroot()

match_count = 0
for poly in root_poly.findall('poly'):
    poly_id = poly.get('id')
    if poly_id in way_names:
        poly.set('name', way_names[poly_id])
        match_count += 1
        
print(f"Matched and named {match_count} polygons.")

tree_poly.write(poly_file, encoding='UTF-8', xml_declaration=True)
print("Done! Updated buildings.poly.xml")
