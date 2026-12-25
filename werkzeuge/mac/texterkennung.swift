// Texterkennung (macOS Vision, läuft nur lokal). Aufruf: texterkennung BILD… ; Ausgabe je Bild: Nummer, Tab, erkannter Text
import Vision
import AppKit
let files=Array(CommandLine.arguments[1...])
let lock=NSLock()
DispatchQueue.concurrentPerform(iterations:files.count){i in autoreleasepool{
 let p=files[i]
 guard let s=CGImageSourceCreateWithURL(URL(fileURLWithPath:p) as CFURL,nil),let im0=CGImageSourceCreateImageAtIndex(s,0,nil) else{return}
 let k=im0.cropping(to:CGRect(x:0,y:20,width:im0.width,height:im0.height-20))!
 let w=k.width*2,h=k.height*2
 let c=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
 c.interpolationQuality = .high;c.draw(k,in:CGRect(x:0,y:0,width:w,height:h))
 let r=VNRecognizeTextRequest();r.recognitionLevel = .accurate;r.recognitionLanguages=["de-DE"];r.usesLanguageCorrection=false
 r.customWords=(ProcessInfo.processInfo.environment["NAMEN"] ?? "").split(separator:" ").map(String.init)
 try? VNImageRequestHandler(cgImage:c.makeImage()!,options:[:]).perform([r])
 var o:[String]=[]
 for x in (r.results ?? []){ for t in x.topCandidates(5){o.append(t.string)} ; o.append("|")}
 lock.lock();print(String(((p as NSString).lastPathComponent as NSString).deletingPathExtension.suffix(4))+"\t"+o.joined(separator:" ~ "));lock.unlock()
}}
