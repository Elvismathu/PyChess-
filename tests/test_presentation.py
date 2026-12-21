from pathlib import Path
import chess
from app.presentation import capture_counts, layout_metrics, piece_path, history_rows
from app.ui import Studio
from app.game import ChessGame

class PageStub:
    def __init__(self,width,height):
        self.width=width
        self.height=height
    def update(self):
        pass

def test_responsive_metrics_and_control_tree():
    for width,height in ((320,640),(390,844),(768,1024),(1024,768),(1440,1000)):
        studio=Studio(PageStub(width,height))
        studio.layout()
        studio.refresh()
        size,panel,wide=layout_metrics(width,height)
        assert size%8==0
        assert studio.board.width==size+16
        assert studio.board_grid.width==size
        assert studio.board.width+(panel+20 if wide else 0)<=width-32
        assert len(studio.cells)==64
        assert all(c.width*8==size for c,*_ in studio.cells)
        assert studio.status.value=="White to move"
        assert studio.bottom_turn.value=="TO MOVE"
        assert studio.top_turn.value==""
        assert studio.history.controls[0].value=="Moves will appear here."
        assert studio.cells[4][1].src.endswith("pieces_studio/black_king.png")
        studio.piece_style="Classic";studio.refresh()
        assert studio.cells[4][1].src=="pieces/black_king.png"

def test_selection_capture_ring_and_flip():
    studio=Studio(PageStub(390,844))
    studio.layout()
    studio.game=ChessGame.replay(["e2e4","d7d5"])
    studio.selection=chess.E4
    studio.refresh()
    d5=(7-chess.square_rank(chess.D5))*8+chess.square_file(chess.D5)
    e5=(7-chess.square_rank(chess.E5))*8+chess.square_file(chess.E5)
    assert studio.cells[d5][2].visible and studio.cells[d5][2].border is not None
    assert studio.cells[e5][2].visible and studio.cells[e5][2].border is None
    studio.game.push_uci("e4d5")
    studio.selection=None;studio.refresh()
    assert "1 captured" in studio.bottom_detail.value
    studio.flip=True;studio.refresh()
    assert "1 captured" in studio.top_detail.value

def test_capture_counts_include_en_passant_and_undo():
    game=ChessGame.replay(["e2e4","a7a6","e4e5","d7d5","e5d6"])
    assert capture_counts(game.board)[chess.WHITE]==[chess.PAWN]
    assert capture_counts(game.board)[chess.BLACK]==[]
    game.undo()
    assert capture_counts(game.board)[chess.WHITE]==[]

def test_history_respects_black_start_fen():
    b=chess.Board("rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 12")
    game=ChessGame(b)
    game.push_uci("e7e5");game.push_uci("g1f3")
    assert history_rows(game.board,game.history)==[(12,"—","e5"),(13,"Nf3","—")]

def test_all_piece_assets_exist():
    root=Path(__file__).resolve().parents[1]/"assets"
    for style in ("Studio 3D","Classic"):
        for color in chess.COLORS:
            for typ in chess.PIECE_TYPES:
                path=root/piece_path(chess.Piece(typ,color),style)
                assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
