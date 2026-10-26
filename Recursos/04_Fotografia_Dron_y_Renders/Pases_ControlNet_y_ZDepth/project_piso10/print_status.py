import json

with open(r"C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\truth\cad_inventory.json", "r", encoding="utf-8") as f:
    inv = json.load(f)

print("Bounds:", inv["spatial_bounds"])
print("\nTop Layers:")
sorted_layers = sorted(inv["layers"].items(), key=lambda x: x[1]["total_entities"], reverse=True)
for name, data in sorted_layers[:35]:
    cnt = data["total_entities"]
    types = list(data["entity_types"].keys())
    print(f"  {name}: {cnt} ({types})")

print("\nTop Blocks:")
sorted_blocks = sorted(inv["blocks"].items(), key=lambda x: x[1], reverse=True)
for name, count in sorted_blocks[:20]:
    print(f"  {name}: {count}")
