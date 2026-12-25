import Cocoa
import WebKit
import UniformTypeIdentifiers

enum Files {
    static let page = Bundle.main.url(forResource:"Pearl",withExtension:"html")!
    static func export(_ to:URL) throws {
        if to.standardizedFileURL == page.standardizedFileURL { return }
        let manager = FileManager.default
        let temp = to.deletingLastPathComponent().appendingPathComponent(".pearl-"+UUID().uuidString+".html")
        try manager.copyItem(at:page,to:temp)
        defer { if manager.fileExists(atPath:temp.path) { try? manager.removeItem(at:temp) } }
        if manager.fileExists(atPath:to.path) { _ = try manager.replaceItemAt(to,withItemAt:temp) }
        else { try manager.moveItem(at:temp,to:to) }
    }
}

final class Pearl: NSObject, NSApplicationDelegate, WKUIDelegate, WKNavigationDelegate, WKScriptMessageHandler {
    var window:NSWindow!
    var reader:WKWebView!
    func item(_ menu:NSMenu,_ title:String,_ selector:Selector,_ key:String="",target:AnyObject?=nil) {
        let entry=menu.addItem(withTitle:title,action:selector,keyEquivalent:key)
        entry.target=target
    }
    func section(_ name:String)->NSMenu{
        let slot=NSApp.mainMenu!.addItem(withTitle:name,action:nil,keyEquivalent:"")
        let list=NSMenu(title:name);slot.submenu=list;return list
    }
    func buildMenu(){
        NSApp.mainMenu=NSMenu()
        let main=section("Pearl")
        item(main,"About Pearl",#selector(NSApplication.orderFrontStandardAboutPanel(_:)))
        main.addItem(.separator())
        item(main,"Hide Pearl",#selector(NSApplication.hide(_:)),"h")
        item(main,"Quit Pearl",#selector(NSApplication.terminate(_:)),"q")
        let file=section("File")
        item(file,"Download HTML…",#selector(download),"s",target:self)
        item(file,"Close Window",#selector(NSWindow.performClose(_:)),"w")
        let edit=section("Edit")
        for (name,key) in [("Undo","z"),("Cut","x"),("Copy","c"),("Paste","v"),("Select All","a")]{
            let selector=name=="Select All" ? "selectAll:" : name.lowercased()+":"
            item(edit,name,NSSelectorFromString(selector),key)
        }
        let view=section("View")
        item(view,"Zoom In",#selector(zoomIn),"=",target:self)
        item(view,"Zoom Out",#selector(zoomOut),"-",target:self)
        item(view,"Actual Size",#selector(resetZoom),"0",target:self)
        item(view,"Enter Full Screen",#selector(NSWindow.toggleFullScreen(_:)),"f")
        view.items.last?.keyEquivalentModifierMask=[.control,.command]
        let windows=section("Window");NSApp.windowsMenu=windows
        item(windows,"Minimize",#selector(NSWindow.performMiniaturize(_:)),"m")
        item(windows,"Zoom",#selector(NSWindow.performZoom(_:)))
    }
    @objc func zoomIn(){reader.pageZoom=min(2,reader.pageZoom+0.1)}
    @objc func zoomOut(){reader.pageZoom=max(0.7,reader.pageZoom-0.1)}
    @objc func resetZoom(){reader.pageZoom=1}
    @objc func download(){offer("Pearl.html",nil)}
    func alert(_ e:Error){NSAlert(error:e).beginSheetModal(for:window)}
    func offer(_ name:String,_ text:String?){
        let panel=NSSavePanel()
        panel.nameFieldStringValue=name
        panel.title=text==nil ? "Download Pearl as HTML" : "Save a copy"
        panel.prompt="Save"
        panel.allowedContentTypes=[text==nil ? .html : name.hasSuffix(".csv") ? .commaSeparatedText : .json]
        panel.canCreateDirectories=true
        panel.directoryURL=FileManager.default.urls(for:.downloadsDirectory,in:.userDomainMask).first
        panel.beginSheetModal(for:window){answer in
            guard answer == .OK,let url=panel.url else{return}
            do{
                if let text=text { try text.write(to:url,atomically:true,encoding:.utf8) }
                else { try Files.export(url) }
                self.reader.evaluateJavaScript("toast('Saved a copy.')",completionHandler:nil)
            }catch{self.alert(error)}
        }
    }
    func userContentController(_ controller: WKUserContentController,didReceive message: WKScriptMessage){
        guard message.frameInfo.isMainFrame,reader.url?.standardizedFileURL==Files.page.standardizedFileURL else{return}
        if message.name=="pearlHTML"{download();return}
        if message.name=="pearlData",let dict=message.body as? [String:String],let name=dict["name"],let text=dict["text"],name.hasSuffix(".csv")||name.hasSuffix(".json") {offer((name as NSString).lastPathComponent,text)}
    }
    func webView(_ webView:WKWebView,runOpenPanelWith parameters:WKOpenPanelParameters,initiatedByFrame frame:WKFrameInfo,completionHandler:@escaping ([URL]?) -> Void){
        let panel=NSOpenPanel();panel.allowsMultipleSelection=parameters.allowsMultipleSelection
        panel.canChooseDirectories=false;panel.canChooseFiles=true
        panel.beginSheetModal(for:window){ response in completionHandler(response == .OK ? panel.urls:nil) }
    }
    func webView(_ webView: WKWebView,runJavaScriptConfirmPanelWithMessage message:String,initiatedByFrame frame:WKFrameInfo,completionHandler:@escaping (Bool)->Void){
        let alert=NSAlert();alert.messageText=message;alert.addButton(withTitle:"Continue");alert.addButton(withTitle:"Cancel")
        alert.beginSheetModal(for:window){r in completionHandler(r == .alertFirstButtonReturn)}
    }
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy)->Void){
        guard let u=action.request.url else{decisionHandler(.cancel);return}
        if u.isFileURL && u.standardizedFileURL==Files.page.standardizedFileURL{decisionHandler(.allow);return}
        if action.navigationType == .linkActivated && u.scheme=="https" {NSWorkspace.shared.open(u)}
        decisionHandler(.cancel)
    }
    func webViewWebContentProcessDidTerminate(_ webView:WKWebView){webView.reload()}
    func applicationDidFinishLaunching(_ notification:Notification){
        buildMenu()
        let screen=NSScreen.main?.visibleFrame.size ?? NSSize(width:1200,height:840)
        let rect=NSRect(x:0,y:0,width:min(1270,screen.width*0.92),height:min(900,screen.height*0.91))
        window=NSWindow(contentRect:rect,styleMask:[.titled,.closable,.resizable,.miniaturizable],backing:.buffered,defer:false)
        window.minSize=NSSize(width:460,height:480)
        window.title="Pearl";window.titlebarAppearsTransparent=true
        window.backgroundColor=NSColor(red:0.977,green:0.962,blue:0.908,alpha:1)
        let config=WKWebViewConfiguration();config.websiteDataStore = .default()
        config.userContentController.add(self,name:"pearlHTML");config.userContentController.add(self,name:"pearlData")
        config.mediaTypesRequiringUserActionForPlayback=[]
        reader=WKWebView(frame:rect,configuration:config)
        reader.uiDelegate=self;reader.navigationDelegate=self;reader.allowsMagnification=true
        window.contentView=reader;window.center()
        window.setFrameAutosaveName("Pearl main window")
        window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps:true)
        reader.loadFileURL(Files.page,allowingReadAccessTo:Files.page.deletingLastPathComponent())
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ sender:NSApplication)->Bool{return true}
}
if CommandLine.arguments.count==3 && CommandLine.arguments[1]=="--verify-export" {
    let target=URL(fileURLWithPath:CommandLine.arguments[2])
    guard !FileManager.default.fileExists(atPath:target.path) else { exit(2) }
    try Files.export(target)
    print("HTML export completed.")
    exit(0)
}
let app=NSApplication.shared
let owner=Pearl()
app.setActivationPolicy(.regular)
app.delegate=owner
app.run()
