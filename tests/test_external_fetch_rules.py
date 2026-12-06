"""Quy tắc lọc ứng viên Wikimedia (chỉ theo tên danh mục / tên tệp, không theo nội dung ảnh)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from external_fetch import MUC_TIEU, danh_muc_bo, tep_bo, wm_license_ok  # noqa: E402


def test_subcategory_rules_on_real_tomato_subcats():
    """Danh mục con thật của Category:Tomatoes (lấy bằng API 06/12/2026)."""
    bo = ["Tomatoes in art", "Tomatoes as food", "Pronunciation of words relating to tomatoes", "SVG tomatoes",
          "Diseases and disorders of Solanum lycopersicum fruits", "Tomato production", "People and tomatoes",
          "Plates with tomatoes", "Tomato processing", "Scarecrows of tomatoes", "Things named after tomatoes",
          "Tomato-shaped objects", "Tomatoes (low quality)", "Tomatoes with other vegetables", "Tomato textures",
          "Mutations in tomatoes", "Tomato harvest", "Tomatoes by country",
          "Tomatoes with seeds germinated inside (fruit viviparity)"]
    giu = ["Cherry tomato", "Close-up photographs of tomatoes", "Cracked tomatoes", "Elongated tomatoes",
           "Organic tomatoes", "Ribbed tomatoes", "Unripe tomatoes", "Zebra tomatoes", "Tomatoes by colour",
           "Tomatoes in Asia", "Tomatoes by background"]
    assert [c for c in bo if not danh_muc_bo(c)] == []
    assert [c for c in giu if danh_muc_bo(c)] == []


def test_subcategory_must_share_root_word():
    """Danh mục con thật thấy trong lần chạy 06/12/2026."""
    assert not danh_muc_bo("Red onions", goc=["Onions", "Red onions"])
    assert danh_muc_bo("Shallot", goc=["Onions", "Red onions"])
    assert danh_muc_bo("Allium atrosanguineum", goc=["Onions"])
    assert not danh_muc_bo("Cherry tomato", goc=["Tomatoes"])
    assert not danh_muc_bo("Baby carrots", goc=["Carrots"]) and not danh_muc_bo("Green carrots", goc=["Carrots"])
    for c in ["Carrot and stick", "Carrots on roads", "Carrot-based beverages",
              "2023-12 meta-analysis finding carrots reduce cancer risk"]:
        assert danh_muc_bo(c, goc=["Carrots"]), c
    for c in ["Videos of potatoes", "Potato museums", "Historical images of potatoes", "Potato appliances"]:
        assert danh_muc_bo(c, goc=["Potatoes"]), c
    assert not danh_muc_bo("Potato cultivars", goc=["Potatoes"])
    assert not danh_muc_bo("Nephelium lappaceum (fruit)", goc=["Rambutan", "Nephelium lappaceum (fruit)"])


def test_far_oos_keeps_food_categories():
    assert not danh_muc_bo("Steamed rice", rau_qua=False) and danh_muc_bo("Steamed rice in art", rau_qua=False)
    assert danh_muc_bo("Human hands holding food") and not danh_muc_bo("Human hands holding food", rau_qua=False)


def test_file_name_rules():
    assert tep_bo("File:Tomato diagram.png") and tep_bo("File:Durio zibethinus - Köhler–s Medizinal-Pflanzen-055.jpg") is False
    assert tep_bo("File:Solanum lycopersicum Plate 12.jpg") and tep_bo("File:Carrot drawing.jpg")
    assert not tep_bo("File:Tomato je.jpg") and not tep_bo("File:Plates with rice.jpg")


def test_license_rule():
    assert wm_license_ok("CC0") and wm_license_ok("CC BY 4.0") and wm_license_ok("CC BY-SA 3.0")
    assert not wm_license_ok("CC BY-NC 4.0") and not wm_license_ok("Public domain") and not wm_license_ok("GFDL")


def test_every_target_has_categories():
    assert len(MUC_TIEU) == 49
    assert all(isinstance(m[4], list) and m[4] for m in MUC_TIEU)
