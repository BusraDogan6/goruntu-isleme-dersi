
import cv2
import numpy as np
import matplotlib.pyplot as plt

klasor = "/content/goruntu-isleme-dersi/Hafta-10/01-Stereo-Matching"

sol = cv2.imread(klasor + "/input/sol.png")
sag = cv2.imread(klasor + "/input/sag.png")

if sol.shape[:2] != sag.shape[:2]:
    sag = cv2.resize(
        sag,
        (sol.shape[1], sol.shape[0])
    )

sol_gri = cv2.cvtColor(
    sol,
    cv2.COLOR_BGR2GRAY
)

sag_gri = cv2.cvtColor(
    sag,
    cv2.COLOR_BGR2GRAY
)

# StereoBM
stereo = cv2.StereoBM_create(
    numDisparities=16 * 6,
    blockSize=15
)

disparity = stereo.compute(
    sol_gri,
    sag_gri
)

disparity = (
    disparity.astype(np.float32) / 16.0
)

# Gecerli disparity degerleri
gecerli = disparity > 0

disparity_normal = np.zeros(
    disparity.shape,
    dtype=np.uint8
)

if np.any(gecerli):

    min_deger = disparity[gecerli].min()
    max_deger = disparity[gecerli].max()

    disparity_normal[gecerli] = (
        (
            disparity[gecerli] - min_deger
        )
        /
        (
            max_deger - min_deger + 1e-6
        )
        * 255
    ).astype(np.uint8)


# Renkli disparity map
disparity_renkli = cv2.applyColorMap(
    disparity_normal,
    cv2.COLORMAP_JET
)

disparity_renkli[
    ~gecerli
] = 0


cv2.imwrite(
    klasor + "/stereoBM_disparity.png",
    disparity_renkli
)


# Genel sonuc
sol_rgb = cv2.cvtColor(
    sol,
    cv2.COLOR_BGR2RGB
)

sag_rgb = cv2.cvtColor(
    sag,
    cv2.COLOR_BGR2RGB
)

disparity_rgb = cv2.cvtColor(
    disparity_renkli,
    cv2.COLOR_BGR2RGB
)


plt.figure(figsize=(18, 6))


plt.subplot(1, 3, 1)
plt.imshow(sol_rgb)
plt.title("Sol Stereo Goruntu")
plt.axis("off")


plt.subplot(1, 3, 2)
plt.imshow(sag_rgb)
plt.title("Sag Stereo Goruntu")
plt.axis("off")


plt.subplot(1, 3, 3)
plt.imshow(disparity_rgb)
plt.title("StereoBM Disparity Map")
plt.axis("off")


plt.tight_layout()

plt.savefig(
    klasor + "/stereoBM_genel_sonuc.png",
    dpi=150
)

plt.show()
