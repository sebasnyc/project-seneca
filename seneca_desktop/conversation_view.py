"""Native formatted conversation; no JavaScript, resource loading or navigation."""
from html import escape
from PySide6.QtGui import QTextCursor,QTextDocument,QTextBlockFormat,QTextCharFormat,QImage
from PySide6.QtCore import QMimeData,QUrl
from PySide6.QtWidgets import QTextBrowser
from .response_format import response_html
from .math_render import MathImages


class ConversationView(QTextBrowser):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.math_images=MathImages()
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
        store=getattr(self,'math_images',None)
        if store is not None and resource_type in (2,QTextDocument.ResourceType.ImageResource):
            asset=store.assets.get(url.toString())
            if asset is not None:return asset.image
        # Only exact generated equation names can resolve. External and model
        # image/file URLs never fall through to Qt's resource loader.
        return None

    def toPlainText(self):
        return _plain_document(self.document(),self.math_images.assets)

    def createMimeDataFromSelection(self):
        document=_InertDocument()
        QTextCursor(document).insertFragment(self.textCursor().selection())
        data=QMimeData();data.setText(_plain_document(document,self.math_images.assets))
        return data

    def clear(self):
        store=getattr(self,'math_images',None)
        if store is not None:
            for key in store.assets:
                self.document().addResource(QTextDocument.ResourceType.ImageResource,QUrl(key),QImage())
            store.clear()
        super().clear()

    def append_message(self,label,text,formatted=False):
        cursor=self.textCursor();cursor.movePosition(QTextCursor.MoveOperation.End)
        plain_block=QTextBlockFormat();plain_char=QTextCharFormat()
        if not self.document().isEmpty():cursor.insertBlock(plain_block,plain_char)
        cursor.setBlockFormat(plain_block);cursor.setCharFormat(plain_char)
        cursor.insertHtml('<p><b style="color:#d5b873">'+escape(label)+'</b></p>')
        cursor.insertBlock(plain_block,plain_char)
        if formatted:cursor.insertHtml(response_html(text,math_renderer=self.math_images.render))
        else:cursor.insertText(text)
        cursor.insertBlock(plain_block,plain_char)
        self.setTextCursor(cursor);self.ensureCursorVisible()


class _InertDocument(QTextDocument):
    def loadResource(self,resource_type,url):return None


def _plain_document(document,assets):
    blocks=[];block=document.begin()
    while block.isValid():
        chunks=[];iterator=block.begin()
        while not iterator.atEnd():
            fragment=iterator.fragment()
            if fragment.isValid():
                fmt=fragment.charFormat()
                asset=assets.get(fmt.toImageFormat().name()) if fmt.isImageFormat() else None
                chunks.append(asset.text if asset is not None else fragment.text())
            iterator+=1
        blocks.append(''.join(chunks).replace('\u2028','\n').replace('\u00a0',' '))
        block=block.next()
    return '\n'.join(blocks)


def spoken_response(text):
    # Share the same formatting interpretation so TTS does not read formatting
    # delimiters aloud. This temporary native document cannot load resources.
    document=_InertDocument();document.setHtml(response_html(text))
    return document.toPlainText().strip()
