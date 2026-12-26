// Findet das Blatt im Foto, rückt es gerade und schneidet den Tisch weg.
// Aufruf über werkzeuge/mac/zuschneiden.sh. Originale werden nur gelesen, nie verändert.
// zuschneiden UNTERLAGEN ZIEL [--neu]
// Liegt in UNTERLAGEN/volle-groesse/ dasselbe Foto schärfer, wird daraus geschnitten. Gesucht wird das Blatt immer
// in der Datei aus UNTERLAGEN/<familie>/, auch feste Ecken beziehen sich auf sie.
import CoreImage
import Foundation
import ImageIO
import Vision
let a = CommandLine.arguments, root = URL(fileURLWithPath: a[1]), out = URL(fileURLWithPath: a[2]), again = a.contains("--neu")
let fm = FileManager.default, ctx = CIContext()
// Nur Fotos von Hand haben eine schräge Perspektive. Bildschirmfotos und Scans aus Archiven sind schon gerade,
// das Geradeziehen würde sie verzerren. Erkannt an der Kamera im Bild, ohne sie am Format 3:4 in Handygröße.
func isPhoto(_ url: URL, _ w: Double, _ h: Double) -> Bool {
  guard let s = CGImageSourceCreateWithURL(url as CFURL, nil), let p = CGImageSourceCopyPropertiesAtIndex(s, 0, nil) as? [CFString: Any] else { return false }
  if (p[kCGImagePropertyTIFFDictionary] as? [CFString: Any])?[kCGImagePropertyTIFFMake] != nil { return true }
  return max(w, h) >= 1500 && abs(max(w, h) / min(w, h) - 4 / 3) < 0.002
}
// ausnahmen.txt: „familie/datei.jpg“ = nicht zuschneiden, „familie/datei.jpg x,y x,y x,y x,y“ = feste Ecken
// in Bildpunkten von oben links: links oben, rechts oben, rechts unten, links unten
var skip = Set<String>(), fixed = [String: [CGPoint]]()
for line in ((try? String(contentsOf: out.appendingPathComponent("ausnahmen.txt"), encoding: .utf8)) ?? "").split(separator: "\n") where !line.hasPrefix("#") {
  let p = line.split(separator: " ").map(String.init)
  let c = p.dropFirst().compactMap { s -> CGPoint? in let n = s.split(separator: ",").compactMap { Double($0) }; return n.count == 2 ? CGPoint(x: n[0], y: n[1]) : nil }
  if p.count == 1 { skip.insert(p[0]) } else if p.count == 5 && c.count == 4 { fixed[p[0]] = c } else { print("ausnahmen.txt: Zeile unklar:", line); exit(1) }
}
for family in try! fm.contentsOfDirectory(atPath: root.path).sorted() where ![out.lastPathComponent, "volle-groesse"].contains(family) {
  let dir = root.appendingPathComponent(family)
  for name in ((try? fm.contentsOfDirectory(atPath: dir.path)) ?? []).sorted() where ["jpg", "jpeg"].contains((name as NSString).pathExtension.lowercased()) {
    let key = "\(family)/\(name)", target = out.appendingPathComponent(key)
    if skip.contains(key) || name.contains("-nah-") { continue }
    guard let im = CIImage(contentsOf: dir.appendingPathComponent(name), options: [.applyOrientationProperty: true]) else { print("PRÜFEN unlesbar:", key); continue }
    let w = im.extent.width, h = im.extent.height
    if fixed[key] == nil && !isPhoto(dir.appendingPathComponent(name), w, h) {
      if fm.fileExists(atPath: target.path) { try! fm.removeItem(at: target); print("wieder Original, kein Handyfoto:", key) }
      continue
    }
    if !again && fm.fileExists(atPath: target.path) { continue }
    var q: [CGPoint], warn = ""
    if let f = fixed[key] { q = f.map { CGPoint(x: $0.x, y: h - $0.y) } } else {
      let r = VNDetectDocumentSegmentationRequest()
      try? VNImageRequestHandler(ciImage: im).perform([r])
      guard let o = r.results?.first else { print("PRÜFEN kein Blatt erkannt:", key); continue }
      let c = [o.topLeft, o.topRight, o.bottomRight, o.bottomLeft]
      if o.confidence < 0.95 { warn = "PRÜFEN unsicher erkannt" }
      if c.filter({ min($0.x, $0.y, 1 - $0.x, 1 - $0.y) < 0.004 }).count > 1 { warn = "PRÜFEN Blatt reicht über den Bildrand" }
      let mx = c.map { $0.x }.reduce(0, +) / 4, my = c.map { $0.y }.reduce(0, +) / 4
      // etwas Rand lassen, damit nichts vom Blatt verloren geht
      q = c.map { CGPoint(x: min(max(mx + ($0.x - mx) * 1.012, 0), 1) * w, y: min(max(my + ($0.y - my) * 1.012, 0), 1) * h) }
    }
    var photo = im
    let sharp = root.appendingPathComponent("volle-groesse/\(key)")
    if fm.fileExists(atPath: sharp.path) {
      guard let big = CIImage(contentsOf: sharp, options: [.applyOrientationProperty: true]) else { print("PRÜFEN scharfe Fassung unlesbar:", key); continue }
      let sx = big.extent.width / w, sy = big.extent.height / h
      if abs(sx / sy - 1) > 0.005 { print("PRÜFEN scharfe Fassung hat andere Maße:", key); continue }
      photo = big; q = q.map { CGPoint(x: $0.x * sx, y: $0.y * sy) }
    }
    let k = photo.applyingFilter("CIPerspectiveCorrection", parameters: ["inputTopLeft": CIVector(cgPoint: q[0]), "inputTopRight": CIVector(cgPoint: q[1]), "inputBottomRight": CIVector(cgPoint: q[2]), "inputBottomLeft": CIVector(cgPoint: q[3])])
    try! fm.createDirectory(at: target.deletingLastPathComponent(), withIntermediateDirectories: true)
    try! ctx.writeJPEGRepresentation(of: k, to: target, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!, options: [kCGImageDestinationLossyCompressionQuality as CIImageRepresentationOption: 0.92])
    print(warn.isEmpty ? "ok" : warn + ":", key)
  }
}
