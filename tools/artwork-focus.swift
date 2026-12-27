import Foundation
import Vision
import ImageIO
import CoreGraphics
let dir = URL(fileURLWithPath: CommandLine.arguments[1])
let output = CommandLine.arguments[2]
let files = try FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil).filter { $0.pathExtension == "webp" }.sorted { $0.lastPathComponent < $1.lastPathComponent }
var result = [String: [String: Double]]()
var failures = 0, faceCount = 0, saliencyCount = 0
for file in files {
 autoreleasepool {
  guard let src = CGImageSourceCreateWithURL(file as CFURL, nil),
    let image = CGImageSourceCreateThumbnailAtIndex(src, 0, [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceThumbnailMaxPixelSize: 640, kCGImageSourceCreateThumbnailWithTransform: true] as CFDictionary) else { failures += 1; return }
  let face = VNDetectFaceRectanglesRequest()
  let saliency = VNGenerateAttentionBasedSaliencyImageRequest()
  do { try VNImageRequestHandler(cgImage: image, options: [:]).perform([face, saliency]) }
  catch { failures += 1 }
  var x = 0.5, y = 0.5
  let salient = saliency.results?.first?.salientObjects?.max(by: { $0.confidence < $1.confidence })?.boundingBox
  if let b = salient { saliencyCount += 1; x = Double(b.midX); y = 1 - Double(b.midY) }
  var entry = [String: Double]()
  if let faces = face.results, !faces.isEmpty {
   faceCount += 1
   let targetX = x, targetY = 1-y
   func score(_ f: VNFaceObservation) -> Double {
    let b = f.boundingBox
    let distance = hypot(Double(b.midX)-targetX,Double(b.midY)-targetY)
    let central = hypot(Double(b.midX)-0.5, Double(b.midY)-0.5)
    return Double(b.width*b.height) / (1 + 2*distance + central)
   }
   if let main = faces.max(by: { score($0) < score($1) }) {
    let b = main.boundingBox
    x = Double(b.midX); y = min(1, 1-Double(b.midY)+0.08)
    entry["left"] = Double(b.minX); entry["right"] = Double(b.maxX)
    entry["top"] = 1-Double(b.maxY); entry["bottom"] = 1-Double(b.minY)
   }
  }
  entry["x"] = x; entry["y"] = y
  result[file.lastPathComponent] = entry
 }
}
let data = try JSONSerialization.data(withJSONObject: result, options: [.sortedKeys, .prettyPrinted])
try data.write(to: URL(fileURLWithPath: output))
print("Analyzed \(result.count) images; \(faceCount) with faces, \(saliencyCount) with saliency, \(failures) failures")
