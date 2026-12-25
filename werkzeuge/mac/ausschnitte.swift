// Schneidet denselben Bereich aus mehreren Bildern aus und legt sie nebeneinander.
import AppKit
// sheet out cols x y w h scale files...
let a=CommandLine.arguments
let out=a[1],cols=Int(a[2])!,x=Int(a[3])!,y=Int(a[4])!,w=Int(a[5])!,h=Int(a[6])!,s=Double(a[7])!
let f=Array(a[8...])
let cw=Int(Double(w)*s),ch=Int(Double(h)*s)+22,rows=(f.count+cols-1)/cols
let c=CGContext(data:nil,width:cw*cols,height:ch*rows,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
c.setFillColor(.white);c.fill(CGRect(x:0,y:0,width:cw*cols,height:ch*rows));c.interpolationQuality = .high
NSGraphicsContext.current=NSGraphicsContext(cgContext:c,flipped:false)
for(i,p) in f.enumerated(){
 guard let src=CGImageSourceCreateWithURL(URL(fileURLWithPath:p) as CFURL,nil),let im=CGImageSourceCreateImageAtIndex(src,0,nil),let k=im.cropping(to:CGRect(x:x,y:y,width:w,height:h)) else{print("fail",p);continue}
 let ox=(i%cols)*cw,oy=(rows-1-i/cols)*ch
 c.draw(k,in:CGRect(x:ox,y:oy,width:cw-6,height:ch-22))
 (String(((p as NSString).lastPathComponent as NSString).deletingPathExtension.suffix(10)) as NSString).draw(at:NSPoint(x:ox+4,y:oy+ch-20),withAttributes:[.font:NSFont.boldSystemFont(ofSize:15),.foregroundColor:NSColor.red])
}
let d=CGImageDestinationCreateWithURL(URL(fileURLWithPath:out) as CFURL,"public.jpeg" as CFString,1,nil)!
CGImageDestinationAddImage(d,c.makeImage()!,nil);CGImageDestinationFinalize(d);print(out,cw*cols,ch*rows)
