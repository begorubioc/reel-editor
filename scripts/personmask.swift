// personmask <video> <width> <height>: writes one 8-bit person mask per video frame to stdout (raw gray, width x height).
import AVFoundation
import CoreImage
import Vision

let args = CommandLine.arguments
let url = URL(fileURLWithPath: args[1])
let W = Int(args[2])!, H = Int(args[3])!

let asset = AVURLAsset(url: url)
let track = asset.tracks(withMediaType: .video)[0]
let reader = try! AVAssetReader(asset: asset)
let out = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
reader.add(out)
reader.startReading()

let request = VNGeneratePersonSegmentationRequest()
request.qualityLevel = .accurate
request.outputPixelFormat = kCVPixelFormatType_OneComponent8
let ctx = CIContext(options: [.workingColorSpace: NSNull()])
var buf = [UInt8](repeating: 0, count: W * H)
var n = 0
let stdout = FileHandle.standardOutput

while let sample = out.copyNextSampleBuffer() {
    guard let pb = CMSampleBufferGetImageBuffer(sample) else { continue }
    let handler = VNImageRequestHandler(cvPixelBuffer: pb, options: [:])
    try? handler.perform([request])
    if let mask = request.results?.first?.pixelBuffer {
        let img = CIImage(cvPixelBuffer: mask)
        let sx = CGFloat(W) / img.extent.width, sy = CGFloat(H) / img.extent.height
        let scaled = img.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
        buf.withUnsafeMutableBytes { p in
            ctx.render(scaled, toBitmap: p.baseAddress!, rowBytes: W, bounds: CGRect(x: 0, y: 0, width: W, height: H),
                       format: .L8, colorSpace: nil)
        }
    } else {
        for i in 0..<buf.count { buf[i] = 0 }
    }
    stdout.write(Data(buf))
    n += 1
    if n % 150 == 0 { FileHandle.standardError.write("\(n) frames\n".data(using: .utf8)!) }
}
FileHandle.standardError.write("done: \(n) frames\n".data(using: .utf8)!)
