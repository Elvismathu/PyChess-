"""Flet 0.28 UI shared by Android, desktop and server-hosted web."""
from __future__ import annotations
import asyncio, json
import chess
import flet as ft
from .settings import *
from .game import ChessGame
from .ai import analyze, LEVELS
from .online import RoomClient
from .puzzles import PUZZLES, solves

def txt(value,size=14,color=TEXT,bold=False,**kwargs):
    return ft.Text(value,size=size,color=color,weight=ft.FontWeight.W_600 if bold else None,**kwargs)

def btn(label, handler, primary=False, **kwargs):
    return ft.ElevatedButton(label,on_click=handler,bgcolor=GREEN if primary else PANEL_ALT,
                             color=BG if primary else TEXT,**kwargs)

def card(content, **kwargs):
    return ft.Container(content=content,bgcolor=PANEL,border_radius=16,
                        border=ft.border.all(1,"#29415B"),padding=14,**kwargs)

class Studio:
    def __init__(self,page,fixed_api=None):
        self.page=page; self.fixed_api=fixed_api
        self.game=ChessGame(); self.mode="Computer"; self.human=chess.WHITE
        self.theme="Green"; self.difficulty="Medium"; self.coords=True; self.motion=True
        self.flip=False; self.selection=None; self.hint=None; self.epoch=0
        self.busy=False; self.room=None; self.room_data=None; self.room_busy=False
        self.poll_task=None; self.puzzle=None; self.puzzle_done=False
        self.profile={"name":"Guest","solved":[]}; self.note=""
        self.api_url=fixed_api or API_URL
        self.cells=[]; self.rows=[]
        self.status=txt("",15,GREEN,True)
        self.top=txt("",16,TEXT,True); self.bottom=txt("",16,TEXT,True)
        self.top_detail=txt("",12,MUTED); self.bottom_detail=txt("",12,MUTED)
        self.details=txt("",13,MUTED,selectable=True)
        self.history=ft.Column([],spacing=4,scroll=ft.ScrollMode.AUTO,height=185)
        self.progress=ft.ProgressRing(width=17,height=17,stroke_width=2,color=CYAN,visible=False)
        self.move_count=txt("0 plies",12,MUTED)
        self.captured=txt("",13,MUTED)
        for pos in range(64):
            img=ft.Image(src="pieces/white_pawn.png",visible=False,fit=ft.ImageFit.CONTAIN,gapless_playback=True)
            mark=ft.Container(width=12,height=12,bgcolor="#66413229",border_radius=20,visible=False)
            coord=txt("",10,"#273C36",True)
            stack=ft.Stack([ft.Container(img,alignment=ft.alignment.center),
                            ft.Container(mark,alignment=ft.alignment.center),
                            ft.Container(coord,alignment=ft.alignment.bottom_left,padding=3)])
            cell=ft.Container(stack,data=pos,on_click=self.on_square,bgcolor="#EAEBC8",animate=80)
            self.cells.append((cell,img,mark,coord))
        for n in range(8):
            self.rows.append(ft.Row([self.cells[n*8+i][0] for i in range(8)],spacing=0))
        self.board=ft.Container(ft.Column(self.rows,spacing=0),border_radius=10,
                clip_behavior=ft.ClipBehavior.HARD_EDGE,border=ft.border.all(2,"#719CA9"),
                shadow=ft.BoxShadow(blur_radius=22,color="#3657DCF0",spread_radius=0))
        self.play=ft.Column([ft.Row([ft.Column([self.top,self.top_detail],spacing=2),
                                      ft.Container(expand=True),self.progress]),
                        self.board,ft.Row([ft.Column([self.bottom,self.bottom_detail],spacing=2),
                                           ft.Container(expand=True),self.captured]),
                        self.status,self.details],spacing=9)
        self.undo_button=btn("Undo",self.undo,expand=True)
        self.claim_button=btn("Claim draw",self.claim,expand=True)
        self.resign_button=btn("Resign",self.resign,expand=True)
        self.hint_button=btn("Analyze / hint",self.analysis)
        self.leave_button=btn("Leave room",self.leave,visible=False)
        self.controls=card(ft.Column([
            txt("MATCH",12,CYAN,True),
            btn("New game",self.new_dialog,True),
            ft.Row([self.undo_button,btn("Flip board",self.flip_board,expand=True)]),
            ft.Row([self.claim_button,self.resign_button]),self.hint_button,self.leave_button,
            ft.Divider(color="#29415B"),ft.Row([txt("MOVE HISTORY",12,CYAN,True),
                                               ft.Container(expand=True),self.move_count]),
            self.history,btn("Export PGN",self.copy_pgn),btn("Import PGN",self.import_dialog),
        ],spacing=10))
        self.nav=ft.Row([btn("Online",self.online_dialog),btn("Academy",self.academy),
                         btn("Profile",self.profile_dialog),btn("Settings",self.settings_dialog)],wrap=True,spacing=6)
        self.header=ft.Row([ft.Container(ft.Row([txt("♞",38,CYAN,True),
                   ft.Column([txt("PyChess Studio",22,TEXT,True),txt("Python edition · v5",11,MUTED)],spacing=0)],spacing=9)),
                   self.nav],wrap=True,alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
        self.content=ft.Column([],spacing=14)
        self.wide_layout=None
        self.root=ft.Column([self.header,ft.Divider(color="#29415B"),self.content],spacing=12,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    def layout(self):
        width=max(240,(self.page.width or 1050)-32)
        wide=width>=780
        size=int(min(620,width-310 if wide else width-4))
        if wide and self.page.height: size=min(size,max(336,int(self.page.height)-220))
        size=max(200,(size//8)*8)
        self.board.width=size+4; self.board.height=size+4
        self.play.width=size+4
        self.controls.width=280 if wide else size+4
        for cell,img,mark,coord in self.cells:
            cell.width=cell.height=size/8
            img.width=img.height=size/8*.83
            mark.width=mark.height=max(8,size/8*.22)
        if self.wide_layout != wide:
            self.content.controls=[ft.Row([self.play,self.controls],spacing=18,
                vertical_alignment=ft.CrossAxisAlignment.START,alignment=ft.MainAxisAlignment.CENTER)
                if wide else ft.Column([self.play,self.controls],spacing=12,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER)]
            self.wide_layout=wide
    def refresh(self):
        b=self.game.board; light,dark=THEMES[self.theme]
        moves=list(b.legal_moves) if not self.game.result() else []
        targets={m.to_square for m in moves if m.from_square==self.selection}
        last=b.peek() if b.move_stack else None
        checked=b.king(b.turn) if b.is_check() else None
        for pos,(cell,img,mark,coord) in enumerate(self.cells):
            sq=chess.square(pos%8,7-pos//8) if not self.flip else chess.square(7-pos%8,pos//8)
            p=b.piece_at(sq); islight=(chess.square_rank(sq)+chess.square_file(sq))%2==1
            bg=light if islight else dark
            if last and sq in (last.from_square,last.to_square): bg="#A5B65E"
            if self.hint and sq in (self.hint.from_square,self.hint.to_square): bg="#68BFC6"
            if sq==checked: bg="#DB756C"
            if sq==self.selection: bg="#E6C54F"
            cell.bgcolor=bg; cell.animate=80 if self.motion else 0
            cell.tooltip=chess.square_name(sq)+(f" · {'White' if p.color else 'Black'} {chess.piece_name(p.piece_type)}" if p else "")
            img.visible=bool(p)
            if p: img.src=f"pieces/{'white' if p.color else 'black'}_{chess.piece_name(p.piece_type)}.png"
            mark.visible=sq in targets
            coord.value=chess.square_name(sq) if self.coords and (pos%8==0 or pos>=56) else ""
            coord.color="#142C38" if islight else "#F6F8FA"
        names={"w":"White","b":"Black"}
        if self.mode=="Computer": names={"w":self.profile["name"] if self.human else "Computer","b":"Computer" if self.human else self.profile["name"]}
        if self.room_data: names=self.room_data["names"]
        if self.puzzle: names={"w":"White · practice","b":"Black · practice"}
        bottom="b" if self.flip else "w"; top="w" if self.flip else "b"
        self.top.value=names[top];self.bottom.value=names[bottom]
        self.top_detail.value=("White" if top=="w" else "Black")+(" · to move" if (b.turn==(top=="w") and not self.game.result()) else "")
        self.bottom_detail.value=("White" if bottom=="w" else "Black")+(" · to move" if (b.turn==(bottom=="w") and not self.game.result()) else "")
        self.status.value="Computer thinking…" if self.busy else self.game.status()
        if self.puzzle: self.status.value=("Puzzle solved!" if self.puzzle_done else self.puzzle[0]+" · Mate in one")
        if self.room_data and not self.room_data["ready"]: self.status.value="Waiting for opponent"
        self.status.color=CYAN if self.game.result() or self.puzzle_done else GREEN
        self.progress.visible=self.busy or self.room_busy
        self.details.value=(f"Room {self.room.code} · You are {'White' if self.room_data['side']=='w' else 'Black'}" if self.room and self.room_data else
                            ("Local AI · "+self.difficulty if self.mode=="Computer" else "Local two-player" if not self.puzzle else "Chess academy"))
        if self.note: self.details.value+="\n"+self.note
        self.undo_button.disabled=bool(self.room or self.puzzle or not b.move_stack)
        self.claim_button.disabled=bool(self.puzzle or self.game.result() or self.busy or self.room_busy or not b.can_claim_draw() or
                                        (self.room_data and self.room_data["side"]!=("w" if b.turn else "b")))
        self.resign_button.disabled=bool(self.puzzle or self.game.result() or self.room_busy or (self.room_data and not self.room_data["ready"]))
        self.hint_button.disabled=bool(self.room or self.busy or self.game.result() or self.puzzle)
        self.leave_button.visible=bool(self.room)
        self.move_count.value=f"{len(self.game.history)} plies"
        self.history.controls=[ft.Row([txt(f"{i//2+1}.",12,MUTED,width=28),
               txt(self.game.history[i],14,TEXT,True,width=65),txt(self.game.history[i+1] if i+1<len(self.game.history) else "",14,TEXT)])
               for i in range(0,len(self.game.history),2)]
        self.page.update()
    def invalidate(self):
        self.epoch+=1; self.busy=False; self.selection=None; self.hint=None
    async def persist(self):
        try:
            await self.page.client_storage.set_async("pychess.v5.prefs",json.dumps(
                {"theme":self.theme,"difficulty":self.difficulty,"coords":self.coords,"motion":self.motion,
                 "profile":self.profile,"api_url":self.api_url if not self.fixed_api else ""}))
        except Exception: pass
    async def load(self):
        try:
            raw=await self.page.client_storage.get_async("pychess.v5.prefs")
            if raw:
                d=json.loads(raw); self.theme=d.get("theme") if d.get("theme") in THEMES else "Green"
                self.difficulty=d.get("difficulty") if d.get("difficulty") in LEVELS else "Medium"
                self.coords=bool(d.get("coords",True)); self.motion=bool(d.get("motion",True))
                if isinstance(d.get("profile"),dict): self.profile.update(d["profile"])
                if not self.fixed_api and d.get("api_url"): self.api_url=d["api_url"]
                self.refresh()
        except Exception: pass
    def dialog(self,title,controls,actions=None):
        d=ft.AlertDialog(modal=True,title=txt(title,21,TEXT,True),
             content=ft.Container(ft.Column(controls,spacing=12,tight=True,scroll=ft.ScrollMode.AUTO),width=340),
             bgcolor=PANEL,scrollable=True)
        async def close(e): self.page.close(d)
        d.actions=actions or [ft.TextButton("Close",on_click=close)]
        self.page.open(d); return d
    async def on_square(self,e):
        b=self.game.board
        if self.busy or self.room_busy or self.game.result() or self.puzzle_done: return
        if self.room_data and (not self.room_data["ready"] or self.room_data["side"]!=("w" if b.turn else "b")): return
        if self.mode=="Computer" and b.turn!=self.human: return
        pos=e.control.data
        sq=chess.square(pos%8,7-pos//8) if not self.flip else chess.square(7-pos%8,pos//8)
        options=[m for m in b.legal_moves if m.from_square==self.selection and m.to_square==sq]
        if len(options)>1:
            stamp=self.epoch
            d=self.dialog("Promote pawn",[txt("Choose the new piece")])
            async def promote(ev):
                self.page.close(d)
                if stamp==self.epoch: await self.commit(ev.control.data)
            d.content.content.controls.extend([btn(chess.piece_name(m.promotion).title(),promote,data=m) for m in options])
            self.page.update();return
        if options: await self.commit(options[0]); return
        p=b.piece_at(sq)
        self.selection=sq if p and p.color==b.turn and sq!=self.selection else None
        self.hint=None;self.refresh()
    async def commit(self,m):
        if m not in self.game.board.legal_moves or self.game.result(): return
        self.selection=None;self.hint=None
        if self.room:
            await self.room_action("move",m.uci()); return
        if self.puzzle:
            if not solves(self.game.board,m):
                self.note="Not mate yet. Try another move."; self.refresh();return
            self.game.push_uci(m.uci());self.puzzle_done=True
            if self.puzzle[0] not in self.profile["solved"]: self.profile["solved"].append(self.puzzle[0])
            self.note="Great move!"; self.refresh();await self.persist();return
        self.game.push_uci(m.uci());self.note="";self.refresh();self.schedule_ai()
    def schedule_ai(self):
        if self.mode=="Computer" and self.game.board.turn!=self.human and not self.game.result() and not self.busy:
            self.busy=True; self.refresh()
            self.page.run_task(self.ai_turn,self.epoch,self.game.board.copy(stack=True))
    async def ai_turn(self,stamp,snapshot):
        try: result=await asyncio.to_thread(analyze,snapshot,self.difficulty)
        except Exception:
            if stamp==self.epoch: self.busy=False;self.note="AI unavailable. Undo or start a new game.";self.refresh()
            return
        if stamp!=self.epoch:return
        self.busy=False
        if result.move and result.move in self.game.board.legal_moves and not self.game.result():
            self.game.push_uci(result.move.uci())
            self.note=f"{result.engine} · depth {result.depth} · {result.nodes:,} nodes"
        self.refresh()
    async def new_dialog(self,e):
        mode=ft.Dropdown(label="Opponent",value="Computer",options=[ft.dropdown.Option(x) for x in ("Computer","Local two-player")])
        color=ft.Dropdown(label="Play as (vs computer)",value="White",options=[ft.dropdown.Option(x) for x in ("White","Black")])
        level=ft.Dropdown(label="Difficulty",value=self.difficulty,options=[ft.dropdown.Option(x) for x in LEVELS])
        d=self.dialog("New game",[mode,color,level,txt("Starting a new game replaces the current board.",12,MUTED)])
        async def start(ev):
            self.page.close(d);self.detach_room();self.invalidate()
            self.game=ChessGame();self.mode=mode.value;self.human=color.value=="White"
            self.flip=self.mode=="Computer" and not self.human;self.difficulty=level.value
            self.puzzle=None;self.puzzle_done=False;self.note="";self.refresh();self.schedule_ai()
        d.actions.append(btn("Start game",start,True));self.page.update()
    async def undo(self,e):
        if self.room or self.puzzle:return
        self.invalidate()
        if self.game.undo() and self.mode=="Computer":
            if self.game.board.turn!=self.human and self.game.board.move_stack:self.game.undo()
        self.note="";self.refresh();self.schedule_ai()
    async def flip_board(self,e): self.flip=not self.flip;self.refresh()
    async def claim(self,e):
        if self.room: await self.room_action("claim");return
        try: self.game.claim_draw();self.invalidate();self.refresh()
        except ValueError as err: self.note=str(err);self.refresh()
    async def resign(self,e):
        d=self.dialog("Resign game?",[txt("This ends the current game.")])
        async def yes(ev):
            self.page.close(d)
            if self.room: await self.room_action("resign");return
            self.invalidate()
            try: self.game.resign(self.human if self.mode=="Computer" else self.game.board.turn)
            except ValueError: return
            self.refresh()
        d.actions.append(btn("Resign",yes));self.page.update()
    async def analysis(self,e):
        if self.room or self.puzzle or self.busy or self.game.result(): return
        stamp=self.epoch; snapshot=self.game.board.copy(stack=True);fen=snapshot.fen()
        message=txt("Analyzing…",15,CYAN);d=self.dialog("Position analysis",[message])
        try: a=await asyncio.to_thread(analyze,snapshot,"Hard")
        except Exception: message.value="Analysis unavailable.";self.page.update();return
        if a.move:
            white=a.score if snapshot.turn else -a.score
            score=f"Mate score ({'White' if white>0 else 'Black'} favored)" if abs(white)>99000 else f"{white/100:+.2f} pawns (White perspective)"
            message.value=f"Suggested move: {snapshot.san(a.move)}\nEvaluation: {score}\n{a.engine} · depth {a.depth} · {a.nodes:,} nodes"
            if stamp==self.epoch and self.game.board.fen()==fen and not self.room:self.hint=a.move
        else:message.value="No legal move."
        self.refresh()
    async def academy(self,e):
        d=self.dialog("Chess academy",[txt("Mate in one · Choose a position",13,MUTED)])
        async def choose(ev):
            self.page.close(d);self.detach_room();self.invalidate()
            self.puzzle=ev.control.data;self.puzzle_done=False
            self.game=ChessGame(chess.Board(self.puzzle[1]));self.mode="Practice";self.flip=not self.game.board.turn
            self.note="Deliver checkmate in one move.";self.refresh()
        for p in PUZZLES:
            d.content.content.controls.append(btn(p[0]+(" · solved" if p[0] in self.profile["solved"] else ""),choose,data=p))
        self.page.update()
    async def profile_dialog(self,e):
        name=ft.TextField(label="Display name",value=self.profile["name"],max_length=24)
        d=self.dialog("Your profile",[name,txt(f"{len(self.profile['solved'])} of {len(PUZZLES)} puzzles solved"),txt("Profile and progress are stored on this device / browser.",12,MUTED)])
        async def save(ev):
            self.profile["name"]=name.value.strip() or "Guest";self.page.close(d);self.refresh();await self.persist()
        d.actions.append(btn("Save",save,True));self.page.update()
    async def settings_dialog(self,e):
        theme=ft.Dropdown(label="Board theme",value=self.theme,options=[ft.dropdown.Option(x) for x in THEMES])
        coords=ft.Checkbox(label="Show coordinates",value=self.coords)
        motion=ft.Checkbox(label="Animate square highlights",value=self.motion)
        d=self.dialog("Appearance",[theme,coords,motion])
        async def save(ev):
            self.theme=theme.value;self.coords=coords.value;self.motion=motion.value;self.page.close(d);self.refresh();await self.persist()
        d.actions.append(btn("Apply",save,True));self.page.update()
    async def copy_pgn(self,e):
        self.dialog("Game PGN",[ft.TextField(value=self.game.pgn(),multiline=True,read_only=True,min_lines=6,max_lines=12,label="Select and copy")])
    async def import_dialog(self,e):
        field=ft.TextField(label="Paste PGN",multiline=True,min_lines=5,max_lines=10)
        error=txt("",12,"#FF9797")
        d=self.dialog("Import a game",[field,error])
        async def load(ev):
            try: g=ChessGame.from_pgn(field.value[:100000])
            except (ValueError,IndexError): error.value="Unable to parse this PGN.";self.page.update();return
            self.page.close(d);self.detach_room();self.invalidate()
            self.game=g;self.mode="Local two-player";self.puzzle=None;self.puzzle_done=False;self.note="Imported game";self.refresh()
        d.actions.append(btn("Load game",load,True));self.page.update()
    def detach_room(self):
        if self.poll_task: self.poll_task.cancel();self.poll_task=None
        self.room=None;self.room_data=None;self.room_busy=False
    async def leave(self,e):
        self.detach_room();self.invalidate();self.game=ChessGame();self.mode="Local two-player";self.note="Left room";self.refresh()
    def sync_room(self,data,force=False):
        if not self.room or data["code"]!=self.room.code or (not force and data["version"]<self.room.version):return
        changed=force or not self.room_data or data["version"]!=self.room.version
        self.room.version=data["version"];self.room_data=data
        if changed:
            g=ChessGame.replay(data["moves"])
            if data["result"] and not g.result():g.adjudication=data["result"];g.reason=data["status"].split(" · ")[0]
            self.game=g;self.selection=None;self.hint=None
        if changed or self.note:
            self.note="";self.refresh()
    async def poll_room(self,room):
        while self.room is room:
            await asyncio.sleep(1)
            if self.room_busy: continue
            try:
                data=await room.state()
                if self.room is room:self.sync_room(data)
            except asyncio.CancelledError:raise
            except Exception:
                if self.room is room:self.note="Connection lost · retrying";self.refresh()
                await asyncio.sleep(3)
    async def room_action(self,action,uci=""):
        room=self.room
        if not room or self.room_busy:return
        self.room_busy=True;self.refresh()
        try:
            d=await room.action(action,uci)
            if self.room is room:self.sync_room(d)
        except Exception as err:
            if self.room is room:self.note=str(err)[:140]
        finally:
            if self.room is room:self.room_busy=False;self.refresh()
    async def online_dialog(self,e):
        name=ft.TextField(label="Display name",value=self.profile["name"],max_length=24)
        url=ft.TextField(label="Hosted API URL",value=self.api_url,visible=not bool(self.fixed_api))
        code=ft.TextField(label="Invitation code",max_length=8)
        msg=txt("Create a private room or find a casual opponent.",13,MUTED)
        d=self.dialog("Online play",[name,url,code,msg])
        async def connect(ev):
            action=ev.control.data
            if action=="join" and len(code.value.strip())!=8:msg.value="Enter an 8-character room code.";self.page.update();return
            for control in d.actions:control.disabled=True
            msg.value="Connecting…";self.page.update()
            try:
                room=RoomClient(self.fixed_api or url.value)
                data=await room.connect(name.value.strip() or "Guest",code.value.strip() if action=="join" else None,action=="match")
            except Exception as err:
                msg.value="Could not connect: "+str(err)[:180]
                for control in d.actions:control.disabled=False
                self.page.update();return
            self.detach_room();self.invalidate();self.puzzle=None;self.puzzle_done=False
            self.room=room;self.room_data=None;self.mode="Online";self.flip=data["side"]=="b"
            self.api_url=room.url;self.page.close(d);self.sync_room(data,True)
            self.poll_task=self.page.run_task(self.poll_room,room)
            await self.persist()
        d.actions.extend([btn("Create",connect,True,data="create"),btn("Join",connect,data="join"),btn("Find match",connect,data="match")])
        self.page.update()
    async def resize(self,e): self.layout();self.refresh()
    async def disconnect(self,e):
        # Cancel polling but preserve in-session credentials for Flet reconnect.
        if self.poll_task:self.poll_task.cancel();self.poll_task=None
    async def reconnect(self,e):
        if self.room and not self.poll_task:self.poll_task=self.page.run_task(self.poll_room,self.room)
    async def start(self):
        p=self.page;p.title=f"{APP_NAME} {VERSION}";p.theme_mode=ft.ThemeMode.DARK
        p.bgcolor=BG;p.padding=16;p.scroll=ft.ScrollMode.AUTO
        p.on_resized=self.resize;p.on_disconnect=self.disconnect;p.on_connect=self.reconnect
        self.layout(); p.add(self.root);self.refresh()
        p.run_task(self.load)

async def main(page:ft.Page,fixed_api=None):
    await Studio(page,fixed_api).start()
