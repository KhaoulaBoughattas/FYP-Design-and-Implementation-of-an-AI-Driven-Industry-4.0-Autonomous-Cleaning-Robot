#!/usr/bin/env python3
"""
train_waste_model.py — Entraîner YOLOv8 sur les images de déchets Leoni
Usage:
  python3 train_waste_model.py --prepare   # préparer le dataset
  python3 train_waste_model.py --train     # entraîner le modèle
  python3 train_waste_model.py --test      # tester sur une image
  python3 train_waste_model.py --all       # tout faire d'un coup

Images attendues dans:
  ~/cleaning_robot_ws/ai_data/LEONI_waste_images/
  Structure:
    cable/     → images de câbles
    plastic/   → bouteilles, plastique
    metal/     → pièces métalliques
    wood/      → morceaux de bois
    paper/     → papier
    cardboard/     → carton
    key/       → clés (objet important → alerte)
    watch/       → watch (objet important → alerte)
    phone/       → telephone (objet important → alerte)
    other/     → autres déchets
"""

"""
train_waste_model.py — CORRIGÉ pour VirtualBox (sans AVX2)
Fixes:
  1. POLARS_SKIP_CPU_CHECK=1 → évite "Illegal instruction"
  2. workers=0 → évite crash multiprocessing VirtualBox
  3. plots=False → évite crash matplotlib headless
  4. imgsz=416, batch=4 → adapté VirtualBox CPU-only
  5. epochs=30 → raisonnable sur CPU
"""
import os, sys, shutil, argparse, yaml, random
from pathlib import Path

# ── FIX CRITIQUE: doit être AVANT import ultralytics ────────
os.environ['POLARS_SKIP_CPU_CHECK'] = '1'

BASE      = Path.home() / "cleaning_robot_ws" / "ai_data"
IMG_SRC   = BASE / "LEONI_waste_images"
DATASET   = BASE / "waste_dataset"
MODEL_OUT = BASE / "waste_model.pt"
YAML_FILE = DATASET / "dataset.yaml"

CLASSES = [
    "cable", "plastic", "metal", "wood",
    "cardboard", "paper", "key", "watch",
    "phone", "other"
]
ALERT_CLASSES = {"key", "watch", "phone"}


def check_deps():
    try:
        import ultralytics
        print(f"✅ ultralytics {ultralytics.__version__}")
        return True
    except ImportError:
        print("❌ pip3 install ultralytics --break-system-packages")
        return False


def prepare_dataset():
    print("\n=== Préparation dataset ===")
    if not IMG_SRC.exists():
        print(f"❌ Dossier introuvable: {IMG_SRC}")
        return False

    total = 0
    found_classes = []
    for cls in CLASSES:
        d = IMG_SRC / cls
        if d.exists():
            imgs = (list(d.glob("*.jpg")) +
                    list(d.glob("*.jpeg")) +
                    list(d.glob("*.png")))
            if imgs:
                total += len(imgs)
                found_classes.append(cls)
                print(f"  {cls}: {len(imgs)} images")

    print(f"Total: {total} images")
    if total < 10:
        print("⚠️  Pas assez d'images")
        return False

    for split in ["train", "val"]:
        (DATASET / "images" / split).mkdir(parents=True, exist_ok=True)
        (DATASET / "labels" / split).mkdir(parents=True, exist_ok=True)

    for cls_idx, cls_name in enumerate(CLASSES):
        cls_dir = IMG_SRC / cls_name
        if not cls_dir.exists():
            continue
        imgs = (list(cls_dir.glob("*.jpg")) +
                list(cls_dir.glob("*.jpeg")) +
                list(cls_dir.glob("*.png")))
        if not imgs:
            continue
        random.shuffle(imgs)
        split_idx = max(1, int(len(imgs) * 0.8))

        for split, split_imgs in [("train", imgs[:split_idx]),
                                   ("val",   imgs[split_idx:] or imgs[:1])]:
            for img_path in split_imgs:
                try:
                    import cv2
                    if cv2.imread(str(img_path)) is None:
                        continue
                except Exception:
                    continue
                dst_img = DATASET/"images"/split/img_path.name
                shutil.copy2(img_path, dst_img)
                dst_lbl = DATASET/"labels"/split/(img_path.stem+".txt")
                with open(dst_lbl, "w") as f:
                    f.write(f"{cls_idx} 0.5 0.5 1.0 1.0\n")

    with open(YAML_FILE, "w") as f:
        yaml.dump({
            "path":  str(DATASET),
            "train": "images/train",
            "val":   "images/val",
            "nc":    len(CLASSES),
            "names": CLASSES
        }, f, default_flow_style=False)

    print(f"✅ Dataset prêt → {YAML_FILE}")
    return True


def train():
    print("\n=== Entraînement YOLOv8 ===")
    if not check_deps():
        return False
    if not YAML_FILE.exists():
        print("❌ Lancer --prepare d'abord")
        return False

    from ultralytics import YOLO

    print("CPU-only mode (VirtualBox sans GPU)")
    print("Paramètres adaptés: epochs=30, imgsz=416, batch=4, workers=0\n")

    model = YOLO("yolov8n.pt")
    results = model.train(
        data     = str(YAML_FILE),
        epochs   = 30,
        imgsz    = 416,    # CORRIGÉ: 416 au lieu de 640 (plus rapide)
        batch    = 4,      # CORRIGÉ: 4 au lieu de 8
        device   = "cpu",
        project  = str(BASE / "runs"),
        name     = "leoni_waste",
        patience = 5,
        save     = True,
        plots    = False,  # CORRIGÉ: évite crash matplotlib headless
        verbose  = False,
        workers  = 0,      # CORRIGÉ: évite crash multiprocessing VirtualBox
    )

    best = Path(results.save_dir) / "weights" / "best.pt"
    if best.exists():
        shutil.copy2(best, MODEL_OUT)
        d = results.results_dict
        print(f"\n✅ Modèle custom: {MODEL_OUT}")
        print(f"   mAP50:     {d.get('metrics/mAP50(B)',0):.3f}")
        print(f"   Précision: {d.get('metrics/precision(B)',0):.3f}")
        print(f"   Rappel:    {d.get('metrics/recall(B)',0):.3f}")
        return True
    else:
        print("⚠️  Erreur entraînement — utiliser yolov8n.pt générique")
        return False


def test_model(image_path=None):
    print("\n=== Test modèle ===")
    if not check_deps():
        return

    from ultralytics import YOLO

    model_path = str(MODEL_OUT) if MODEL_OUT.exists() else "yolov8n.pt"
    print(f"Modèle: {'custom waste_model.pt' if MODEL_OUT.exists() else 'générique yolov8n.pt'}")
    model = YOLO(model_path)

    if image_path and Path(image_path).exists():
        test_img = image_path
    else:
        found = (list((DATASET/"images"/"val").glob("*.jpg")) +
                 list((BASE/"detections").glob("*.jpg")))
        if not found:
            print("⚠️  Fournir une image: --test /chemin/image.jpg")
            return
        test_img = str(found[0])

    print(f"Image: {test_img}")
    results = model(test_img, conf=0.25, verbose=False)
    print(f"Détections: {len(results[0].boxes)}")

    for box in results[0].boxes:
        cls_id   = int(box.cls[0])
        cls_name = model.names[cls_id]
        conf     = float(box.conf[0])
        alert    = cls_name in ALERT_CLASSES
        print(f"  {'🚨' if alert else '🗑️'} {cls_name}: {conf:.1%}"
              f"{'  ← ALERTE!' if alert else ''}")

    out = str(BASE / "test_result.jpg")
    results[0].save(filename=out)
    print(f"✅ Résultat sauvegardé: {out}")


def main():
    # CORRIGÉ: ajouter variable ENV avant tout
    os.environ['POLARS_SKIP_CPU_CHECK'] = '1'

    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--train',   action='store_true')
    parser.add_argument('--test',    action='store_true')
    parser.add_argument('--all',     action='store_true')
    parser.add_argument('--image',   type=str, default=None)
    args = parser.parse_args()

    print("╔══════════════════════════════════════════╗")
    print("║  YOLOv8 Leoni Waste — VirtualBox Fix    ║")
    print("╚══════════════════════════════════════════╝")

    if args.all or not any([args.prepare, args.train, args.test]):
        prepare_dataset(); train(); test_model(args.image)
    else:
        if args.prepare: prepare_dataset()
        if args.train:   train()
        if args.test:    test_model(args.image)


if __name__ == '__main__':
    main()
