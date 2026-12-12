"""Ham durum şeması ve step() çıktı sözleşmesi (normalize EDİLMEMİŞ değerler).

Koordinat ve birim kuralları
----------------------------
- Koordinat sistemi PyGame ile aynı: orijin ekranın SOL ÜST köşesi,
  x sağa doğru, y AŞAĞI doğru artar.
- Uzunluk birimi piksel (px), zaman birimi saniye (s), hız birimi px/s.
- Tüm gözlem değerleri float'tır.

Alanlar
-------
bird_y         [px]   Kuşun merkezinin y'si. 0.0 = tavan, 540.0 = zemin.
bird_vy        [px/s] Kuşun dikey hızı. Negatif = yukarı, pozitif = aşağı (düşüş).
dist_to_pipe_x [px]   Kuşun sıradaki boruyu tamamen terk etmesine kalan yatay mesafe (>= 0):
                      (borunun sol kenarı x + boru genişliği + kuş yarıçapı) - kuşun merkez x'i.
                      Sıradaki boru: kuşun gövdesinin (yarıçap dahil) henüz tamamen
                      terk etmediği ilk boru.
dist_to_gap_y  [px]   bird_y - gap_center_y. gap_center_y = (gap_top + gap_bottom) / 2.
                      Negatif = kuş açıklık merkezinin üstünde, pozitif = altında.

step(action) çıktısı
--------------------
(obs, done, info)
  obs  : RawObservation  (yukarıdaki 4 anahtar)
  done : bool            (çarpışma ya da 500 engel sınırı -> True)
  info : StepInfo        ({"score": int, "step_count": int})
reset() yalnızca obs döndürür.
"""
from typing import Tuple, TypedDict


class RawObservation(TypedDict):
    bird_y: float          # px, 0 = tavan, aşağı pozitif
    bird_vy: float         # px/s, - yukarı / + aşağı
    dist_to_pipe_x: float  # px, >= 0, kuşun boruyu tamamen terk etmesine kalan mesafe
    dist_to_gap_y: float   # px, bird_y - gap_center_y


class StepInfo(TypedDict):
    score: int       # bu bölümde geçilen engel sayısı
    step_count: int  # reset()'ten beri geçen adım (kare) sayısı


StepResult = Tuple[RawObservation, bool, StepInfo]

OBS_KEYS = ("bird_y", "bird_vy", "dist_to_pipe_x", "dist_to_gap_y")  # sabit sıra


def create_raw_observation(
    bird_y: float,
    bird_vy: float,
    dist_to_pipe_x: float,
    dist_to_gap_y: float,
) -> RawObservation:
    """4 temel veriyi standart sözlük formatına çevirir."""
    return {
        "bird_y": float(bird_y),
        "bird_vy": float(bird_vy),
        "dist_to_pipe_x": float(dist_to_pipe_x),
        "dist_to_gap_y": float(dist_to_gap_y),
    }


# ---------------------------------------------------------------- örnek şablon
# FlapEnv(seed=0).reset() çıktısı: kuş ekranın ortasında, hızı 0, ilk boru sağda.
EXAMPLE_OBSERVATION: RawObservation = {
    "bird_y": 270.0,
    "bird_vy": 0.0,
    "dist_to_pipe_x": 916.0,
    "dist_to_gap_y": -62.0,
}

# İlk adımda "zıpla" (1) sonrası step() çıktısı (değerler yuvarlanmıştır).
EXAMPLE_STEP_RESULT: StepResult = (
    {
        "bird_y": 262.89,
        "bird_vy": -426.67,
        "dist_to_pipe_x": 912.0,
        "dist_to_gap_y": -69.11,
    },
    False,
    {"score": 0, "step_count": 1},
)
