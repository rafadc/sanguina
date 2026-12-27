// The file that macOS asks the program to open: a double click, "Open with", or the icon of the Dock. The window library
// does not have this message, so its delegate learns it here, before the program begins.
#import <AppKit/AppKit.h>
#import <objc/runtime.h>
#include <stdint.h>

static NSString *g_asked;

static void open_files(id self, SEL _cmd, NSApplication *app, NSArray<NSString *> *files) {
    (void)self;
    (void)_cmd;
    // there is one window: of several files, the last one
    g_asked = [files.lastObject copy];
    [app replyToOpenOrPrint:NSApplicationDelegateReplySuccess];
}

__attribute__((constructor)) static void teach(void) {
    Class c = NSClassFromString(@"UiAppDelegate");
    if (c) class_addMethod(c, @selector(application:openFiles:), (IMP)open_files, "v@:@@");
}

/// Puts the path in `out`, once, and gives its length: 0 if there is none or it does not fit. In the thread of the window.
uint64_t sanguina_asked_path(uint8_t *out, uint64_t room) {
    NSString *path = g_asked;
    g_asked = nil;
    const char *s = path.fileSystemRepresentation;
    uint64_t n = s ? strlen(s) : 0;
    if (n == 0 || n > room) return 0;
    memcpy(out, s, n);
    return n;
}
