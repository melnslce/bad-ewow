from PIL import Image, ImageDraw, ImageFont
import csv
#frames: 15fps, 3288 frames, 480x360
#opens as list(list(...)) -> rows: 0-username 1-path 2-lives 3-relativeRank place 4:6-rr total,avg,std 7:23- relativeRank rounds
#cells are 57x24, tile as 16x30, pixels per cell: 30x12
frameSize = (480,360)
cells = (16,30)
outputFileName = "ewowOut_"
#changed paths to format as str and use colour values, 0:DNP, 1:Death, 2:Post-10 Prize, 3:Pre-10 Prize, 4:Survive, 5:Elim
with open("ewowrr.csv", encoding="utf8") as csvdat:
    data = csv.reader(csvdat,delimiter=',', quotechar='"')
    datlist = []
    for x in data:
        datlist.append(list(x))
l = [Image.open(f"l{a}.png") for a in range(4)]
p = [Image.open(f"p{a}.png") for a in range(6)]
regular = ImageFont.truetype("static/HankenGrotesk-Regular.ttf", 17)
italic = ImageFont.truetype("static/HankenGrotesk-Italic.ttf", 14)
bold = ImageFont.truetype("static/HankenGrotesk-SemiBold.ttf", 17)
def loadFrame(frame):
    frame = str(frame)
    while not len(frame) == 4:
        frame = "0" + frame
    cellPxs = []
    cellRow = []
    cellVals = []
    with Image.open(f"output_{frame}.png") as imageFrame:
        frameVals = imageFrame.load()
    #repeat for each cell in frame
    for cy in range(cells[1]):
        for cx in range(cells[0]):
            #average pixels in cell
            for y in range(int(frameSize[1]/cells[1])):
                for x in range(int(frameSize[0]/cells[0])):
                    cellPxs.append(frameVals[int(frameSize[0]/cells[0]*cx)+x,int(frameSize[1]/cells[1]*cy)+y][0]) #idiot cat forgot to change x value after copying and pasting
            cellPxs = []
        cellVals.append(cellRow)
        cellRow = []
    return cellVals #list of vals 0-5
def bestFit(path):
    best = [(None,100) for _ in range(cells[1])]
    for e in range(len(datlist)):
        diff = 0
        acc = 1
        for n in range(len(path)):
            diff += abs((path[n])-int(datlist[e][1][n+1]))
        acc = diff/len(path)
        inserted = False
        for v in range(len(best)):
                if acc < best[v][1] and not inserted:
                    del best[-1]
                    best.insert(v,(e,acc))
                    inserted = True
    return best
def framePaths(frame): #use after loadFrame
    listFrame = [None for _ in range(cells[1])]
    for n in range(len(frame)):
        paths = bestFit(frame[n])
        found = False
        for p in paths:
            if not found and listFrame.count(p[0]) == 0:
                listFrame[n] = p[0]
                found = True
    return listFrame
def frameUI(listFrame):
    bg = Image.open("sheet16x30.png")
    y = 46
    d = ImageDraw.Draw(bg)
    for e in listFrame:
        #background colours
        x = 0
        w = datlist[e]
        bg.paste(l[int(w[2])],(0,y))
        x += 542
        for q in range(len(w[1])-1):
            path = w[1][1:]
            bg.paste(p[int(path[q])],(x,y))
            x += 70
        if int(w[2]) == 0:
            c = (96,87,87)
        else:
            c = (0,0,0)
        #rr_rank, username, rr_total4, rr_avg5, rr_std6, rr per round7-22
        d.text((25,y+14),w[3], font=italic, fill=c, align="center", anchor="mm")
        d.text((180,y+14),w[0], font=regular, fill=c, align="center", anchor="mm")
        d.text((355,y+14),w[4], font=bold, fill=c, align="center", anchor="mm")
        d.text((430,y+14),w[5], font=regular, fill=c, align="center", anchor="mm")
        d.text((500,y+14),w[6], font=regular, fill=c, align="center", anchor="mm")
        for x in range(cells[0]):
            c = (0,0,0)
            f = regular
            if w[1][x+1] == "2" or w[1][x+1] == "3":
                f = bold
            elif w[1][x+1] == "1":
                c = (93,20,20)
            elif w[1][x+1] == "0":
                c = (96,87,87)
            d.text((577+70*x,y+14),w[7+x], font=f, fill=c, align="center", anchor="mm")
        y += 29
    return bg
def DEBUGDEFAULT(frame):
    lcel= loadFrame(frame)
    bg = Image.open("sheet16x30.png")
    y = 46
    d = ImageDraw.Draw(bg)
    for r in range(cells[1]):
        x = 542
        path = lcel[r]
        for q in range(cells[0]):
            bg.paste(p[int(path[q])],(x,y))
            x += 70
        y += 29
    bg.show()
def frame(f, debug=True):
    frame = loadFrame(f)
    listFrame = framePaths(frame)
    ui = frameUI(listFrame)
    if debug:
        ui.show()
    else:
        ui.save(f"{outputFileName}{f}.png")
total = 3288
start = 1
for f in range(start, start+total):
    frame(f,debug=False)
    print(f"\r{f-start}/{total}", end="")
print("\rdone")