"""Train the leaf-disease CNN (MobileNetV2 transfer learning).
1) Download PlantVillage (folders like Tomato___Early_blight/*.jpg) into backend/data/plantvillage  (Kaggle: 'PlantVillage dataset')
   Optional: add folders for Rice___Blast etc. from other public datasets - any folder-per-class dataset works.
2) python train_disease.py --epochs 5 --max-per-class 400     (CPU-friendly subset; remove --max-per-class for full data)"""
import argparse, json, os, pathlib, random, numpy as np
import tensorflow as tf
ap = argparse.ArgumentParser(); ap.add_argument("--data", default="data/plantvillage"); ap.add_argument("--epochs", type=int, default=5); ap.add_argument("--max-per-class", type=int, default=0); a = ap.parse_args()
root = pathlib.Path(a.data); classes = sorted(d.name for d in root.iterdir() if d.is_dir()); assert classes, f"No class folders in {root}"
random.seed(0); files, labels = [], []
for i, c in enumerate(classes):
    fs = [str(p) for p in (root / c).iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")]; random.shuffle(fs)
    if a.max_per_class: fs = fs[:a.max_per_class]
    files += fs; labels += [i] * len(fs)
idx = list(range(len(files))); random.shuffle(idx); files = [files[i] for i in idx]; labels = [labels[i] for i in idx]
n = len(files); a1, a2 = int(.8 * n), int(.9 * n)       # 80/10/10 train/val/test, split by image BEFORE training
def ds(f, l, train):
    def load(p, y): return tf.image.resize(tf.io.decode_image(tf.io.read_file(p), channels=3, expand_animations=False), (224, 224)), y
    d = tf.data.Dataset.from_tensor_slices((f, l)).map(load, num_parallel_calls=tf.data.AUTOTUNE)
    return (d.shuffle(1000) if train else d).batch(32).prefetch(tf.data.AUTOTUNE)
tr, va, te = ds(files[:a1], labels[:a1], True), ds(files[a1:a2], labels[a1:a2], False), ds(files[a2:], labels[a2:], False)
base = tf.keras.applications.MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights="imagenet"); base.trainable = False
aug = tf.keras.Sequential([tf.keras.layers.RandomFlip("horizontal_and_vertical"), tf.keras.layers.RandomRotation(.15), tf.keras.layers.RandomZoom(.15)])
inp = tf.keras.Input((224, 224, 3)); x = aug(inp); x = tf.keras.layers.Rescaling(1 / 127.5, offset=-1)(x); x = base(x, training=False)
x = tf.keras.layers.GlobalAveragePooling2D()(x); x = tf.keras.layers.Dropout(.3)(x); out = tf.keras.layers.Dense(len(classes), activation="softmax")(x)
m = tf.keras.Model(inp, out); m.compile("adam", "sparse_categorical_crossentropy", metrics=["accuracy"]); m.fit(tr, validation_data=va, epochs=a.epochs)
loss, acc = m.evaluate(te); pred = np.concatenate([m.predict(x, verbose=0).argmax(1) for x, _ in te]); true = np.array(labels[a2:])
per = {c: float((pred[true == i] == i).mean()) if (true == i).any() else None for i, c in enumerate(classes)}
os.makedirs("models", exist_ok=True); m.save("models/disease_model.keras"); json.dump(classes, open("models/disease_classes.json", "w"))
json.dump({"source": f"{a.data} ({n} images, {len(classes)} classes)", "test_accuracy": float(acc), "n_test": len(true), "per_class_recall": per, "epochs": a.epochs, "architecture": "MobileNetV2 (ImageNet) + dense head"}, open("models/disease_metrics.json", "w"), indent=1)
print("Held-out TEST accuracy:", acc)
