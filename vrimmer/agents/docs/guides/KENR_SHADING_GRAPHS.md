# Kenr shading graphs

A graph controls how one material turns the scene's lighting into colour. For
example, you can keep an existing toon ramp, use its shadow band to drive a
print pattern, and leave the highlights clean. The graph belongs to the
material. All clips sharing that material see the edit.

## Try a graph

1. Open **Shading**, select a 3D object and choose its material slot.
2. In **Style**, choose **Stylised** and **Build Shading Graph**. You can
   also search for **Edit Shading Graph**.
3. Under **Start from**, choose **Soft portrait** for warm facial shadows,
   **Newsprint** for dots, **Crosshatch** for two sets of ink lines, or
   **Dry brush** for layered strokes. **Light ramp** starts with the current
   response multiplied by one.
4. Choose a node, then its operation and the source of each input. A source
   can be a number, a colour, a shading input or another node. **Add Node**
   connects a new node after the current output. **Remove Node** reconnects
   its users to its first input. Choose **Output** to set the final colour.
5. Use the sphere to preview the draft. **Apply** validates all connections
   and updates the material in one undo step. A rejected draft stays open
   for correction. **Cancel** discards the draft. Save your project after
   applying. **Clear** removes the saved graph and keeps the light ramp,
   highlight and rim.

To reuse a graph, choose **Import or Copy Graph**, copy the JSON and paste
it in the same control on another material. Choose **Load Nodes**, then
**Apply**. To keep a graph while viewing the physical material, switch to
**Physical**. Switching back to **Stylised** restores it.

## Example for set_material

This graph puts dark ink in the shadows. Replace `mat1` with a material ID
from `list_materials`. To paste just the graph in the inspector, copy the
object inside `graph`.

```json
{
  "material_id": "mat1",
  "response": {
    "kind": "stylised",
    "graph": {
      "version": 1,
      "nodes": [
        {"id":"shade","op":"invert","inputs":["band"]},
        {"id":"weight","op":"multiply","inputs":["shade",0.4]},
        {"id":"ink","op":"hatch","inputs":["weight",7,35]},
        {"id":"print","op":"mix","inputs":["base",[0.015,0.01,0.03],"ink"]}
      ],
      "output": "print"
    }
  }
}
```

The same response works in `add_material` and in the `look` object of
`apply_look`. A graph edit replaces the whole graph. Omit `graph` to keep it.
Send `"graph": null` to remove it. `get_material` returns the saved graph.
The four bundled graphs
can be used directly as graph values.

## Inputs

Colours use linear RGB. A number supplies the same value to all three
channels. The graph returns RGB before emission and the view transform.

| Name | Value |
| --- | --- |
| `base` | The current stylised response including the ramp, tint, highlight and rim |
| `albedo` | Surface colour including the base colour texture |
| `light` | Diffuse light received by the surface before its own colour |
| `specular` | Specular light excluding emission |
| `level` | Brightest channel of received light divided by the material's light level |
| `band` | The filtered ramp value at that level |
| `facing` | Normal dotted with view direction, clamped to 0–1 |
| `rim` | One minus facing |
| `tint` | The material's shadow tint |

## Operations

| Operation | Inputs, in order | Result |
| --- | --- | --- |
| `add`, `subtract`, `multiply`, `min`, `max` | A, B | Per-channel arithmetic |
| `mix` | From, to, amount | Blend with amount clamped to 0–1 |
| `smoothstep` | Low, high, value | Smooth transition from zero to one, minimum span 0.001 |
| `clamp`, `invert` | Value | Clamp to 0–1 or subtract from one |
| `luminance`, `red`, `green`, `blue` | Colour | Rec. 709 luminance or a single channel, repeated across RGB |
| `hatch`, `halftone`, `brush` | Coverage, spacing, angle | A mask of lines, dots or wavy strokes. Use it as the amount in a mix |

Patterns use the first channel of each input. Coverage ranges from zero to
one, spacing from 2 to 512 rendered pixels, and angle is in degrees. Patterns
stay on the screen like printed ink as objects move. Their apparent size
depends on render resolution. Use material inputs to control where ink appears.
Graph constants are static. Existing keyed light level, tint, rim and other
response controls still affect the inputs that read them.

## Version 1 limits

Use 1–24 nodes with unique IDs of 1–48 ASCII letters, digits, hyphens or
underscores. Input names are reserved. Node order is free. Every node must
feed the output, directly or indirectly, without cycles. Up to 12 distinct
numeric or RGB constants are shared within the graph. Each channel ranges
from −1024 to 1024. Intermediate results use that same range and negative
output is clipped to black. Up to eight intermediate values can be live at
once. If a graph reaches that limit, combine branches earlier or simplify
them. A graph cannot execute arbitrary shader source.

An older or incompatible reader may show the ordinary stylised response.
Keep a useful light ramp as a fallback.
