import cv2

class VirtualKeyboard:
    def __init__(self, frame_w, frame_h):
        self.layout = [
            ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
            ["A", "S", "D", "F", "G", "H", "J", "K", "L"],
            ["Z", "X", "C", "V", "B", "N", "M"],
            ["SPACE", "BACKSPACE", "ENTER"],
        ]

        self.text = ""
        self.was_clicked = None
        self.is_clicked = None

        kb_w = int(frame_w * 0.85)
        start_x = (frame_w - kb_w) // 2
        gap = 10

        max_cols = 10
        key_w = (kb_w - gap * (max_cols - 1)) // max_cols
        key_h = int(key_w * 0.85)

        total_kb_h = len(self.layout) * key_h + (len(self.layout) - 1) * gap
        start_y = frame_h - total_kb_h - 30  

        self.key_boxes = {}

        for row_idx, row in enumerate(self.layout):
            y = start_y + row_idx * (key_h + gap)

            if row_idx < 3:
                row_w = len(row) * key_w + (len(row) - 1) * gap
                x = start_x + (kb_w - row_w) // 2
                for key in row:
                    self.key_boxes[key] = (x, y, key_w, key_h)
                    x += key_w + gap
            else:
                ratios = [0.60, 0.22, 0.18]
                usable_w = kb_w - gap * (len(row) - 1)
                x = start_x
                for key, ratio in zip(row, ratios):
                    w = int(usable_w * ratio)
                    self.key_boxes[key] = (x, y, w, key_h)
                    x += w + gap

    def hovered_key(self,px:float,py:float):
        for key,(x,y,w,h) in self.key_boxes.items():
            if x<=px<=x+w and y<=py<=y+h:
                return key
        return None

    def clicked_key(self, hovered_key, is_pinching):
        clicked_key = None
        if hovered_key!=self.was_clicked and is_pinching:
            clicked_key = hovered_key
            self.was_clicked = clicked_key
        elif is_pinching:
            self.was_clicked = hovered_key
        else:
            self.was_clicked = None
        return clicked_key
            


    def apply_click(self,clicked_key):
        if clicked_key == "SPACE":
            self.text += " "
        elif clicked_key == "BACKSPACE":
            self.text = self.text[:-1]
        elif clicked_key == "ENTER":
            self.text += "\n"
        else:
            self.text += clicked_key


    def clear(self):
        self.text = ""


    def draw(self, frame, pointer, is_pinching):
        overlay = frame.copy()

        hovered_key = None
        clicked_key = None
        if pointer is not None:
            px,py = pointer
            hovered_key = self.hovered_key(px,py)
            clicked_key = self.clicked_key(hovered_key,is_pinching) 
            
        for key, (x, y, w, h) in self.key_boxes.items():
            if key == clicked_key:
                color = (0, 200, 0)       
                border = (0, 255, 0)
            elif key == hovered_key:
                color = (120, 120, 140)   
                border = (255, 255, 0)
            else:
                color = (60, 60, 70)      
                border = (200, 200, 200)

            cv2.rectangle(overlay, (x, y), (x + w, y + h), color, -1)
            cv2.rectangle(overlay, (x, y), (x + w, y + h), border, 2)

            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.8 if len(key) > 1 else 1.0
            thickness = 2
            (tw, th), _ = cv2.getTextSize(key, font, font_scale, thickness)
            text_x = x + (w - tw) // 2
            text_y = y + (h + th) // 2

            cv2.putText(
                overlay, key, (text_x, text_y),
                font, font_scale, (255, 255, 255), thickness, cv2.LINE_AA
            )

        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
        if clicked_key is not None:
            self.apply_click(clicked_key)
        return frame
