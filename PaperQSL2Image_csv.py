# Created: 2026/12/12 19:11:50
# Last modified: 2026/12/20 09:54:30

import os

import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import ctypes
import time
from ctypes import *
from ctypes.wintypes import *
from threading import Thread

import keyboard

import datetime
import re

import csv

import winocr
import asyncio
import threading
from concurrent.futures import Future

global _loop

IMAGEDIR=r'C:\Hamlog'

HAMLOG_CSV_DIR=b'C:\\Hamlog\\CSV'
HAMLOG_CSV_FILE=datetime.datetime.strftime(datetime.datetime.now(), '%Y%m%d') + '.csv'

global log, csvData

root = tk.Tk()

# Win32 API 定数
VK_LWIN = 0x5B
VK_LSHIFT = 0xA0
VK_T = 0x54
KEYEVENTF_KEYUP = 0x0002

user32 = ctypes.windll.user32

fileList = []
fileListIdx = -1

qslList = []
qslListIdx = -1

def clearQslList():
    global qslList, qslListIdx
    qslList = []
    qslListIdx = -1

    widget = root.nametowidget('rFrame.qslList')
    widget.delete(0,tk.END)

def setQslRec(recs, items):
    tRec = fileList[fileListIdx]
    if recs != None:
        tRec['RECS'] = recs
        tRec['ITEMS'] = items
    else:
        tRec.pop['RECS']
        tRec.pop['ITEMS'] 
    fileList[fileListIdx] = tRec

def send_win_shift_t():
    """Win + Shift + T キーイベントを送信する"""
    # キーを押下 (Down)
    user32.keybd_event(VK_LWIN, 0, 0, 0)
    user32.keybd_event(VK_LSHIFT, 0, 0, 0)
    user32.keybd_event(VK_T, 0, 0, 0)

    time.sleep(0.05)  # OSが認識するためのわずかな待機

    # キーを解放 (Up) ※押した時と逆順にするのが安全
    user32.keybd_event(VK_T, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(VK_LSHIFT, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(VK_LWIN, 0, KEYEVENTF_KEYUP, 0)

def wait_and_paste():
    """クリップボードの変更を監視し、結果をEntryに代入する"""
    # 現在のクリップボードの内容を退避（空の場合は空文字）
    try:
        old_clip = root.clipboard_get()
    except tk.TclError:
        old_clip = ""

    # Win + Shift + T を送信
    send_win_shift_t()

    # クリップボードが更新されるまで最大15秒待機
    for _ in range(150):
        time.sleep(0.1)
        try:
            current_clip = root.clipboard_get()
            # クリップボードの内容が変わったら取得成功とみなす
            if current_clip != old_clip and current_clip.strip() != "":
                # メインスレッドでGUIを更新
                # print(f'{current_clip}')
                root.after(0, update_entry, current_clip)
                return
        except tk.TclError:
            pass
def correctCallsign(entry):
    corrected = entry
    if len(corrected) > 5:
        if not corrected[2] in '0123456789':
            if corrected[2] in 'I':
                corrected = corrected[0:2] + '1' + corrected[3:]
            elif corrected[2] in 'OØ':
                corrected = corrected[0:2] + '0' + corrected[3:]
    # print(f'corrected: {corrected}')
    return corrected

def checkCallsignPattern(text):
    rv = ''
    text = correctCallsign(text)
    for x in text:
        if x in "ABCDEFGHIJKLMNOPQRSTUVWXYZ01234567890":
            if x == '/':
                break
            rv += x
        else:
            print(f'check char:{x} {hex(ord(x))}')
    return rv

def update_entry(text):
    """Entryウィジェットの値を書き換える"""
    # print(f'text: {text}')
    cs = checkCallsignPattern(text)
    callsign_setText(cs)

def callsign_setText(txt):
    entry = root.nametowidget('cFrame.callsign')
    entry.delete(0, tk.END)
    entry.insert(0, txt)
    # ウィンドウを最前面に戻す（任意）
    if len(txt) != 6:
        entry.config(bg='yellow')
    else:
        entry.config(bg='white')
    entry.focus_set()
    root.lift()

def setDb(callsign, date, time, frq, mode):
    fileList = root.nametowidget('lFrame.fileList')

def on_button_click():
    # GUIがフリーズしないよう別スレッドで監視を実行
    Thread(target=wait_and_paste, daemon=True).start()

def setFileName(name):
    widget = root.nametowidget('cFrame.fileName')
    widget.delete(0, tk.END)
    widget.insert(0, name)

callsign_p = '([J78][A-Z][0-9IOΦ][A-Z]{2,})'
callsign_p_c = re.compile(callsign_p)

def checkCallsign(result):
    if result is None :
        return ''

    c_result = callsign_p_c.findall(result.text)
    txt = ''
    if c_result is not None:
        for txt in c_result:
            # print(f"txt: {txt} {txt[2]}")
            if txt[2] in 'I':
                txt = txt[0:2] + '1' + txt[3:]
                # print(f'called ')
            if txt[2] in 'OΦ':
                txt = txt[0:2] + '0' + txt[3:]
            if txt == 'JK1NBV':
                txt = ''
            return txt
    return txt

async def getCallsignFromImage(img):
    result = await winocr.recognize_pil(img, "ja")
    # print(f'result: {result} {result.text}')
    if result is None:
        return ''
    txt = checkCallsign(result)
    return txt

def update_ui(callsign):
    callsign_setText(callsign)

def handle_error(e):
    print(f'OCR Error: {e}')

# File が選択された場合の処理
def on_select(event):
    global fileListIdx

    widget = event.widget
    if fileListIdx != -1:
        widget.itemconfig(fileListIdx, bg='white')
        if 'RECS' in fileList[fileListIdx] :
            widget.itemconfig(fileListIdx, bg='papaya whip')
        fileListIdx = -1

    indices = widget.curselection()  #
    # print(f'fileListIdx: {fileListIdx}')
    if indices:
        fileListIdx = indices[0]
        widget.itemconfig(fileListIdx, bg='gray')
        value = widget.get(indices[0])  #
        img = Image.open(os.path.join(IMAGEDIR, value))
        imgOcr = img
        img.thumbnail((960, 600), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        # print("選択中:", value)
        canvas = root.nametowidget('cFrame.canvas')
        canvas.create_image(0, 0, image=photo, anchor=tk. NW)
        canvas.config(scrollregion=(0,0,img.width,img.height))
        canvas.image = photo

        setFileName(value)

        data = fileList[fileListIdx]
        if 'RECS' in data:
            callsign_setText(data['RECS'][0]['CALLSIGN'])

            on_searchQsl()
            qslList_w = root.nametowidget('rFrame.qslList')
            n = qslList_w.size()
            for item in data['ITEMS']:
                for i in range(0,n):
                    if item == qslList_w.get(i):
                        qslList_w.itemconfig(i, bg='papaya whip')
                        break
        else:
            future = run_async(getCallsignFromImage(img))

            def _on_done(fut: Future):
                try:
                    callsign = fut.result()
                except Exception as exc:
                    root.after(0, lambda e=exc: handle_error(e))
                    return
                root.after(0, lambda c=callsign: update_ui(c))

            future.add_done_callback(_on_done)
            clearQslList()

def on_enter_pressed(event):
    fileList_w = root.nametowidget("lFrame.fileList")
    if fileListIdx + 1 != fileList_w.size:
        fileList_w.selection_clear(0,tk.END)
        fileList_w.select_set(fileListIdx+1)
        fileList_w.event_generate("<<ListboxSelect>>")

def qslList_on_select(event):
    global fileListIdx

    widget = event.widget
    indices = widget.curselection()
    # print(f'{indices}')
    if indices:
        qsls = []
        items = []
        for i in indices:
            qsls.append(qslList[i])
            items.append(widget.get(i))
        setQslRec(qsls, items)
        # print(f'{qsls}')

        if keyboard.is_pressed("shift") or keyboard.is_pressed("control"):
            return
        fileList_w = root.nametowidget('lFrame.fileList')
        if fileListIdx + 1 != fileList_w.size:
            fileList_w.selection_clear(0,tk.END)
            fileList_w.select_set(fileListIdx+1)
            fileList_w.event_generate("<<ListboxSelect>>")

# Set Image Directory
def setImageDir(event):
    global IMAGEDIR
    file_dir = filedialog.askdirectory(
        title="ディレクトリを選択",
        initialdir=IMAGEDIR
    )
    if file_dir == '':
        return
    
    IMAGEDIR = file_dir
    widget = event.widget
    widget.delete(0,tk.END)
    widget.insert(0,file_dir)
    updateList()

def setCsvFileName(event):
    global HAMLOG_CSV_FILE

    csvFile = filedialog.askopenfile(
        title="CSV File Name",
        initialdir=HAMLOG_CSV_DIR,
        initialfile=HAMLOG_CSV_FILE
    )

    if csvFile == '':
        return

    HAMLOG_CSV_FILE = csvFile.name
    # print(f'{HAMLOG_CSV_FILE}')
    # csvFile.close()
    widget = event.widget
    widget.delete(0,tk.END)
    widget.insert(0,HAMLOG_CSV_FILE)
    initDb(HAMLOG_CSV_FILE)

    imageDir_w = root.nametowidget('tFrame.srcDirName')
    imageDir_w.focus_set()

def strTodatetime(dt):
    diff = 0
    if 'U' in dt:
        dt = dt.replace('U','')
        diff = 9
    elif 'J' in dt:
        dt = dt.replace('J','')
        diff = 0

    return datetime.datetime.strptime(dt, "%y/%m/%d %H:%M")+datetime.timedelta(hours=diff)

def createQslRec(callsign, datetime, freq, mode, qsl):
    # print(f'createQslRec')
    rec = {}
    rec['CALLSIGN'] = callsign
    rec['DATETIME'] = datetime
    rec['FREQ'] = freq
    rec['MODE'] = mode
    rec['QSL'] = qsl
    return rec

def on_searchQsl(event=None):
    global log, qslList

    callsign_w = root.nametowidget('cFrame.callsign')
    callsign = callsign_w.get().upper()
    callsign_w.delete(0,tk.END)
    callsign_w.insert(0,callsign)
    print(f'{callsign}')
    
    # listをクリアする
    list_w = root.nametowidget('rFrame.qslList')
    list_w.delete(0,tk.END)
    qslList = []

    xCallSign = create_string_buffer(callsign.encode())
    idx = 0
    try:
        for i in range(0, len(csvData)):
            rno = i + 1
            csvRow = csvData[i]
            call = csvRow['CALLSIGN']
            parts = call.split('/')
            if len(parts) ==1:
                xCall = call
            else:
                if len(parts[0]) > len(parts[1]) :
                    xCall = parts[0]
                else:
                    xCall = parts[1]

            if xCall == callsign:
                v = ""
                date = csvRow['DATE']
                time = csvRow['TIME']
                freq = csvRow['FREQ']
                mode = csvRow['MODE']
                qsl = csvRow['QSL']

                xDt = strTodatetime(date + " " + time)
                displayDt = datetime.datetime.strftime(xDt, "%y/%m(%b)/%d %H:%M")           
                dbDt = datetime.datetime.strftime(xDt, "%y%m%d_%H%M")           
                v = f'{call:9} {displayDt} {freq:6} {mode} {qsl}'
                list_w.insert(tk.END, v)

                rec = createQslRec(callsign, dbDt, freq, mode, qsl)
                # print(f'{rec}')

                if len(qsl) == 3 and qsl[2] != ' ':
                    list_w.itemconfig(idx, bg='gray')

                qslList.append(rec)
                idx+=1
                # print(f'v: {v} {xDt}')

        list_w.update_idletasks()
    except Exception as inst:
        print(f'Error: {inst.args})

def createCmd():
    s=''

    target_w = root.nametowidget('rFrame.bFrame.imgOutputDir')
    targetDir = target_w.get()

    if targetDir == '':
        return ''

    for item in fileList:
        imgFile = item['FILEPATH']
        if not 'RECS' in item:
            # print(f'imgFile: {imgFile}')
            continue

        for rec in item['RECS']:
            callsign = rec['CALLSIGN']
            xDateTime = rec['DATETIME']
            freq = rec['FREQ']
            mode = rec['MODE']

            if callsign =='' or xDateTime == '' or freq == '' or mode == '':
                # print(f'Error: {callsign} {xDateTime} {freq} {mode}')
                pass
            else:
                s += f'COPY "{imgFile}" "{targetDir}\\{callsign}_{xDateTime}_{freq}_{mode}_P.jpg"\n'.replace('/','\\')

    return s

def on_output_button_click():
    outputDir_w = root.nametowidget('rFrame.bFrame.outputDir')
    dirName = outputDir_w.get()
    if dirName == '':
        return

    fileName = f'convert_{datetime.datetime.strftime(datetime.datetime.now(),'%Y%m%d_%H%M%S')}.bat'
    path = os.path.join(dirName, fileName)

    cmds = createCmd()
    if cmds != '':
        with open(path, "w") as fh:
            fh.write(cmds)

def setOutputDir(event):
    file_dir = filedialog.askdirectory(
        title="ディレクトリを選択",
        initialdir=IMAGEDIR
    )
    if file_dir == '':
        return
    
    widget = event.widget
    widget.delete(0,tk.END)
    widget.insert(0,file_dir)

def createUI():
    root.title("QSLカード 画像名変更ツール")

    # Top Frame
    tFrame = tk.Frame(root, name='tFrame')
    tFrame.grid(row=0, column=1, columnspan=1)

    # Left Frame
    lFrame = tk.Frame(root,name='lFrame')
    lFrame.grid(row=1,column=0)

    # Center Frame 
    cFrame = tk.Frame(root,name='cFrame')
    cFrame.grid(row=1,column=1)

    # Right Frame
    rFrame = tk.Frame(root,name='rFrame')
    rFrame.grid(row=1,column=2)

    # Top Frame / CSV File Label
    csvFileLabel = tk.Label(tFrame, text="CSV File: ")
    csvFileLabel.grid(row=0, column=0, sticky="e")

    # Top Frame / CSVFileName
    csvFileName = tk.Entry(tFrame, width=50)
    csvFileName.grid(row=0, column=1, sticky="ew")
    csvFileName.bind('<Return>', setCsvFileName)

    # Top Frame / Label
    dirName_label = tk.Label(tFrame, text="イメージディレクトリ: ")
    dirName_label.grid(row=1, column=0)

    # Top Frame / Directory名
    dirName = tk.Entry(tFrame, name='srcDirName', width=50, font=("",12), textvariable=IMAGEDIR)
    dirName.grid(row=1, column=1)
    dirName.bind('<Return>', setImageDir)

    # Left Frame / File List ScrollBar
    flScrollBar = tk.Scrollbar(lFrame, orient='vertical')
    flScrollBar.pack(side='right', fill='y')

    # Left Frame / File List
    fileList_w = tk.Listbox(lFrame, name='fileList', yscrollcommand=flScrollBar.set, height=8, exportselection=False)
    fileList_w.pack(side='left', fill='both', expand=True)
    flScrollBar.config(command=fileList_w.yview)
    fileList_w.bind("<<ListboxSelect>>", on_select) 
    fileList_w.bind("<Return>", on_enter_pressed)
    fileList_w.bind("<KP_Enter>", on_enter_pressed)

    # Center Frame / Canvas
    canvas = tk.Canvas(cFrame, name='canvas', bg='white',width=640, height=400, scrollregion=(0,0,640,400))
    canvas.grid(row=0,column=0,columnspan=2)

    cXScrollbar = tk.Scrollbar(cFrame, name='cXScrollbar', orient='horizontal', command=canvas.xview)
    cYScrollbar = tk.Scrollbar(cFrame, name='cYScrollbar', orient='vertical', command=canvas.yview)

    canvas.config(xscrollcommand=cXScrollbar.set, yscrollcommand=cYScrollbar.set)

    cXScrollbar.grid(row=1,column=0,columnspan=2,sticky="ew")
    cYScrollbar.grid(row=0,column=2,sticky="ns")

    # CenterFrame / FileName ラベル
    imgOutputDirLabel_w = tk.Label(cFrame, name="fileNameLabel", text='ファイル名:')
    imgOutputDirLabel_w.grid(row=2, column=0, sticky=tk.E)

    # Center Frame / FileName
    fileName_w = tk.Entry(cFrame, name='fileName', width=50, font=("", 12))
    fileName_w.grid(row=2, column=1,columnspan=1,sticky=tk.W)
    
    # Center Frame / コールサイン認識ボタン
    btn = tk.Button(cFrame,name='btn',text='コールサイン認識',command=on_button_click)
    btn.grid(row=3, column=0)

    # Center Frame / コールサイン
    callsign = tk.Entry(cFrame, name='callsign', width=10, font=("",16))
    callsign.grid(row=3, column=1,sticky=tk.W)
    callsign.bind('<Return>', on_searchQsl)

    # Right Frame / QSLリスト ScrollBar
    qslScrollBar = tk.Scrollbar(rFrame,orient='vertical')
    qslScrollBar.pack(side='right', fill='y')

    # Right Frame / QSLリスト
    qslList_w = tk.Listbox(rFrame,name='qslList',yscrollcommand=qslScrollBar.set, height=8, width=40, font=("MS ゴシック",12), selectmode='extended', exportselection=False)
    qslList_w.pack(fill='both', expand=True)
    qslList_w.bind("<<ListboxSelect>>", qslList_on_select) 
    qslScrollBar.config(command=qslList_w.yview)

    bFrame = tk.Frame(rFrame, name='bFrame')
    bFrame.pack(side='bottom', fill='both', expand=True)

    # イメージターゲット ラベル
    imgOutputDirLabel_w = tk.Label(bFrame, name="imgOutputDirLabel", text='イメージ出力先:')
    imgOutputDirLabel_w.grid(row=0, column=0,sticky=tk.E)
    
    # イメージターゲット
    imgOutputDir_w = tk.Entry(bFrame, name="imgOutputDir", width=50)
    imgOutputDir_w.grid(row=0, column=1)
    imgOutputDir_w.bind('<Return>', setOutputDir)

    # イメージターゲット ラベル
    cmdOutputDirLabel_w = tk.Label(bFrame, name="cmdOutputDirLabel", text='コマンドファイル出力先:')
    cmdOutputDirLabel_w.grid(row=1, column=0, sticky=tk.E)
    
    # コマンド出力ディレクトリ
    outputDir_w = tk.Entry(bFrame, name='outputDir', width=50)
    outputDir_w.grid(row=1, column=1)
    outputDir_w.bind('<Return>', setOutputDir)

    # 出力ボタン
    outputBtn = tk.Button(bFrame, name='outputBtn',text='出力',command=on_output_button_click)
    outputBtn.grid(row=1,column=2)
    
    csvFileName.focus_set()

# File List Update
def updateList():
    global fileList
    fileList = []
    
    fileList_w = root.nametowidget('lFrame.fileList')
    fileList_w.delete(0,tk.END)
    for f in os.listdir(IMAGEDIR):
        if 'jpg' in f:
            fileList_w.insert(tk.END, f)

            rec={'FILEPATH': os.path.join(IMAGEDIR, f)}
            fileList.append(rec)

# Application Closing
def on_closing():
    root.destroy()

def run_async(coro) -> Future:
    return asyncio.run_coroutine_threadsafe(coro, _loop)

def initDb(csvFile):
    global log, csvData

    columns = ["CALLSIGN", "DATE", "TIME", "HIS", "MY", "FREQ", "MODE", "JCC", "GLID", "QSL", "NAME", "RMK1", "RMK2", "FLAG", "USER"]

    with open(csvFile, mode="r", encoding="cp932") as f:
    # fieldnames を指定すると、1行目もデータとして読み込まれる
        csvData = list(csv.DictReader(f, fieldnames=columns))

def init_thread():
    global _loop

    _loop = asyncio.new_event_loop()
    threading.Thread(target=_loop.run_forever, daemon=True).start()

def init():
    # initDb()
    init_thread()

def main():
    createUI()
    init()
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == '__main__':
    main()