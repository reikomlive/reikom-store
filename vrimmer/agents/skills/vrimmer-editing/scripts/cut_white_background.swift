import CoreGraphics
import ImageIO
import Foundation
import UniformTypeIdentifiers
// The real app icon with only the white outside its rounded square made clear.
let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: CommandLine.arguments[1]) as CFURL, nil)!
let img = CGImageSourceCreateImageAtIndex(src, 0, nil)!
let w = img.width, h = img.height
var px = [UInt8](repeating: 0, count: w*h*4)
let ctx = CGContext(data: &px, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w*4, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
var clear = [Bool](repeating: false, count: w*h)
var stack = [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]
while let (x,y) = stack.popLast() {
  if x < 0 || y < 0 || x >= w || y >= h { continue }
  let k = y*w+x; if clear[k] { continue }
  let i = k*4; if !(px[i] > 248 && px[i+1] > 248 && px[i+2] > 248) { continue }
  clear[k] = true; stack += [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
}
let navy: [Double] = [26, 26, 46]
for y in 0..<h { for x in 0..<w {
  let k = y*w+x, i = k*4
  if clear[k] { px[i]=0; px[i+1]=0; px[i+2]=0; px[i+3]=0; continue }
  var near = false
  for dy in -3...3 { for dx in -3...3 { let xx = x+dx, yy = y+dy
    if xx >= 0 && yy >= 0 && xx < w && yy < h && clear[yy*w+xx] { near = true } } }
  if !near { continue }
  // the edge blends navy into white: take the white back out
  let a = min(1, max(0, (255 - Double(px[i])) / (255 - navy[0])))
  px[i] = UInt8(navy[0]*a); px[i+1] = UInt8(navy[1]*a); px[i+2] = UInt8(navy[2]*a); px[i+3] = UInt8(255*a)
}}
let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: CommandLine.arguments[2]) as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(dest, ctx.makeImage()!, nil); CGImageDestinationFinalize(dest)
