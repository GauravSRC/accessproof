"""Optional desktop sanity check. No device metrics or field accuracy."""
import argparse
import hashlib
from io import BytesIO
from pathlib import Path
import struct
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
from ai_edge_litert.interpreter import Interpreter
from PIL import Image

MODEL = Path(__file__).parent / "app/src/main/assets/efficientdet.tflite"
DIGEST = "0720bf247bd76e6594ea28fa9c6f7c5242be774818997dbbeffc4da460c723bb"
EXAMPLE = "https://raw.githubusercontent.com/pjreddie/darknet/master/data/dog.jpg"
EXAMPLE_HASH = "5a9522051c3cec2bbd2f6323fccba32e8fbf3ddcc2b3e2fd46b04c720bc6f866"


def verify_metadata(data):
    # Read just the V001 FlatBuffer of this checksum-pinned model. The schema
    # and decoding equations are linked in README.md.
    def unpack(code, position):
        return struct.unpack_from("<" + code, data, position)[0]

    def pointer(position):
        return position + unpack("i", position)

    def field(table, ordinal):
        vtable = table - unpack("i", table)
        offset = 4 + 2 * ordinal
        if offset >= unpack("H", vtable):
            return None
        delta = unpack("H", vtable + offset)
        return table + delta if delta else None

    root = pointer(data.index(b"V001") - 4)
    settings = pointer(field(root, 2))
    assert [unpack("i", field(settings, i)) for i in range(3)] == [90, 19206, 4]
    assert all(unpack("f", field(settings, i)) == 1 for i in range(6, 10))
    assert unpack("B", field(settings, 10)) == 1
    assert field(settings, 11) is None  # probabilities, no extra sigmoid
    options = pointer(field(root, 1))
    schema = pointer(field(options, 0))
    vector = pointer(field(schema, 0))
    index = 0
    error = 0
    for grid in (40, 20, 10, 5, 3):
        for y in range(grid):
            for x in range(grid):
                for scale in range(3):
                    base = 3 / grid * 2 ** (scale / 3)
                    for ratio in (1, 2, .5):
                        expected = [(x+.5)/grid, (y+.5)/grid, base*ratio**.5, base/ratio**.5]
                        table = pointer(vector + 4 + 4 * index)
                        for i, value in enumerate(expected):
                            error = max(error, abs(unpack("f", field(table, i)) - value))
                        index += 1
    assert index == unpack("i", vector) == 19206 and error < 1e-6
    print(f"{index} anchors checked, max absolute error {error:.3g}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--public-example", action="store_true", help="fetch one pinned test image into RAM")
    args = parser.parse_args()
    data = MODEL.read_bytes()
    assert hashlib.sha256(data).hexdigest() == DIGEST
    labels = ZipFile(BytesIO(data)).read("labels.txt").decode().splitlines()
    assert (labels[1], labels[61]) == ("bicycle", "chair")
    verify_metadata(data)

    runner = Interpreter(model_content=data, num_threads=2)
    runner.allocate_tensors()

    def run(pixels):
        runner.set_tensor(runner.get_input_details()[0]["index"], pixels[None, ...])
        runner.invoke()
        scores, boxes = [runner.get_tensor(t["index"])[0] for t in runner.get_output_details()]
        assert scores.shape == (19206, 90) and boxes.shape == (19206, 4)
        return scores

    neutral = run(np.full((320, 320, 3), 127, dtype=np.uint8))
    assert neutral[:, [1, 61]].max() < .35
    print("Desktop CPU inference passed on neutral image")
    if args.public_example:
        with urlopen(EXAMPLE, timeout=30) as response:
            data = response.read()
        assert hashlib.sha256(data).hexdigest() == EXAMPLE_HASH
        image = Image.open(BytesIO(data)).convert("RGB").resize((320, 320), Image.Resampling.BILINEAR)
        scores = run(np.asarray(image, dtype=np.uint8))
        score = float(scores[:, 1].max())
        print(f"Desktop public image maximum bicycle score {score}")
        assert score >= .35


if __name__ == "__main__":
    main()
