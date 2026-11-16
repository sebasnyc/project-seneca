"""Native formatted conversation; no JavaScript, resource loading or navigation."""
from html import escape
from PySide6.QtGui import QTextCursor,QTextDocument,QTextBlockFormat,QTextCharFormat
from PySide6.QtWidgets import QTextBrowser
from .response_format import response_html


class ConversationView(QTextBrowser):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.setReadOnly(True);self.setOpenLinks(False);self.setOpenExternalLinks(False)
        self.document().setDefaultStyleSheet("""
            p {margin-top:6px;margin-bottom:10px;}
            h1,h2,h3,h4 {color:#ffdf9e;}
            pre {background-color:#303837;color:#eee9dc;padding:10px;white-space:pre-wrap;}
            code {font-family:Consolas;background-color:#303837;color:#cfebe5;}
            th,td {padding:6px;border:1px solid #6d6755;}
            blockquote {color:#cdc6b6;margin-left:14px;}
        """)

    def loadResource(self,resource_type,url):
        # Defense in depth: even a future renderer change cannot read image/file
        # URLs through QTextDocument or make network requests.
        return None

    def append_message(self,label,text,formatted=False):
        cursor=self.textCursor();cursor.movePosition(QTextCursor.MoveOperation.End)
        plain_block=QTextBlockFormat();plain_char=QTextCharFormat()
        if not self.document().isEmpty():cursor.insertBlock(plain_block,plain_char)
        cursor.setBlockFormat(plain_block);cursor.setCharFormat(plain_char)
        cursor.insertHtml('<p><b style="color:#d5b873">'+escape(label)+'</b></p>')
        cursor.insertBlock(plain_block,plain_char)
        if formatted:cursor.insertHtml(response_html(text))
        else:cursor.insertText(text)
        cursor.insertBlock(plain_block,plain_char)
        self.setTextCursor(cursor);self.ensureCursorVisible()


def spoken_response(text):
    # Share the same formatting interpretation so TTS does not read formatting
    # delimiters aloud. This temporary native document cannot load resources.
    class TextOnlyDocument(QTextDocument):
        def loadResource(self,resource_type,url):return None
    document=TextOnlyDocument();document.setHtml(response_html(text))
    return document.toPlainText().strip()
