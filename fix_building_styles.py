import xml.etree.ElementTree as ET
import os

poly_file = 'buildings.poly.xml'

print(f"Reading {poly_file} to fix styling...")
tree = ET.parse(poly_file)
root = tree.getroot()

changed = 0
for poly in root.findall('poly'):
    # Change blue default color to solid grey
    if poly.get('color') == '51,128,255':
        poly.set('color', '150,150,150,255')
    
    # Fill the polygon so it's solid, not outlined
    if poly.get('fill') == '0':
        poly.set('fill', '1')
        
    # Raise the layer so the text isn't hidden beneath roads or other geometry
    # layer -1 is beneath everything. Layer 1 is above roads.
    poly.set('layer', '4.00')
    changed += 1

tree.write(poly_file, encoding='UTF-8', xml_declaration=True)
print(f"Updated {changed} polygons: changed to grey, solid fill, layer 4.0")
