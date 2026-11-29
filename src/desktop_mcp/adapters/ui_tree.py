import win32gui
from pywinauto import Desktop
from ..config import settings
from ..core.models import Rect, Element


class UI:
    def tree(self, max_depth, only_interactive):
        handle = win32gui.GetForegroundWindow()
        if not handle:
            raise ValueError("No foreground window")
        root = Desktop(backend="uia").window(handle=handle).wrapper_object()
        pending = [(root, 0)]
        elements = []
        visited = 0
        while pending and len(elements) < settings.tree_limit and visited < 2000:
            item, depth = pending.pop()
            visited += 1
            info = item.element_info
            r = item.rectangle()
            interactive = item.is_enabled() and (info.element.CurrentIsKeyboardFocusable or
                info.control_type in {"Button", "CheckBox", "MenuItem", "Hyperlink", "ListItem", "Slider", "TabItem"})
            if r.width() > 0 and r.height() > 0 and (interactive or not only_interactive):
                bounds = Rect(left=r.left, top=r.top, width=r.width(), height=r.height())
                elements.append(Element(name=info.name, control_type=info.control_type, automation_id=info.automation_id,
                                        center_x=r.left+r.width()//2, center_y=r.top+r.height()//2,
                                        bounding_rect=bounds).model_dump())
            if depth < max_depth:
                pending.extend((child, depth+1) for child in reversed(item.children()))
        return dict(elements=elements, truncated=bool(pending))