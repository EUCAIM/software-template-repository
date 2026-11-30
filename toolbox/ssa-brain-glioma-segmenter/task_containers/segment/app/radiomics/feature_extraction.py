from pathlib import Path
import os
import time
import json
import argparse
import numpy as np
import pandas as pd
import nibabel as nib
import cc3d
from scipy.ndimage import binary_dilation, generate_binary_structure


def load_json(path):
    with open(path, 'r') as f:
        return json.load(f)

def save_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)

def extract_feature(paramfile, data_path, seg_path, pid, seq, region='wt', tmpp='.'):
    img_path = data_path / f"{pid}-{seq}.nii.gz"
    tmp_path = Path(tmpp) / f"{pid}-{seq}.json"
    cmd = f"pyradiomics {str(img_path)} {str(seg_path)} -o {str(tmp_path)} -f json --param {str(paramfile)}"
    os.system(cmd)
    # load features
    new_dict = {'StudyID': pid}
    dt = load_json(tmp_path)
    tmp_path.unlink()
    # rename features
    old_dict = dt[0]
    for k in old_dict.keys():
        if k.startswith('original_shape_'):
            new_k = k.replace('original_shape_', f'{region}_shape_', 1)
            new_dict[new_k] = old_dict[k]
        elif k.startswith('original_'):
            new_k = k.replace('original_', f'{region}_{seq}_', 1)
            new_dict[new_k] = old_dict[k]

    return new_dict


def extract_case(paramfile, data_path, seg_path, pid, region='wt', tmpp='.'):
    sequences = ['t1n', 't1c', 't2w', 't2f']
    new_dict = {}
    for seq in sequences:
        feature = extract_feature(paramfile, data_path, seg_path, pid, seq, region, tmpp)
        if seq == 't1n':
            for k in feature.keys():
                new_dict[k] = feature[k]
        else:
            for k in feature.keys():
                if not (k.startswith('StudyID') or k.startswith(f'{region}_shape')):
                    new_dict[k] = feature[k]
    return new_dict

def create_dilation(seg_path, out_path, dilation_factor=3, region='wt'):
    img_obj = nib.load(seg_path)
    img_data = img_obj.get_fdata()
    if region == 'wt':
        binary_seg = np.where(img_data > 0, 1, 0)
    elif region == 'tc':
        binary_seg = np.where(img_data == 2, 0, img_data)
        binary_seg = np.where(binary_seg > 0, 1, 0)
    elif region == 'et':
        binary_seg = np.where(img_data == 3, 1, 0)
    
    # dilation_struct = generate_binary_structure(3, 1)
    # dilated_seg = binary_dilation(binary_seg, structure=dilation_struct, iterations=dilation_factor)

    labels_out, n = cc3d.connected_components(binary_seg, connectivity=26, return_N=True)
    vol_max = 0
    label_max = 0
    # vol_s = []
    for i in range(n):
        tmp = np.where(labels_out == i+1, 1, 0)
        vol = np.count_nonzero(tmp)
        if vol > vol_max:
            vol_max = vol
            label_max = i+1
        # vol_s.append(vol)

    dilated_seg = np.where(labels_out == label_max, 1, 0)
    seg_obj = nib.Nifti1Image(dilated_seg.astype(np.int8), img_obj.affine)
    nib.save(seg_obj, out_path)

def extract_all(paramfile, data_root, data_json, output_path, dilation_factor=3, region='wt', tmpp='.'):
    data = load_json(data_json)
    data_path = data_root / data['validation'][0]['label'].split('/')[0]
    cases = [x['label'].split('/')[1] for x in data['validation']]
    
    features = []
    t0 = time.time()
    for i, case in enumerate(cases):
        dilated_seg_path = Path(tmpp) / f"{case}_{region}_dilated.nii.gz"
        seg_path = data_path / case / f"{case}-seg.nii.gz"
        create_dilation(seg_path, dilated_seg_path, dilation_factor, region)

        features.append(extract_case(paramfile, data_path / case, dilated_seg_path, case, region, tmpp))
        dilated_seg_path.unlink()

        t1 = (time.time() - t0) / 60.0
        print(f"{i+1:04d} {case} extraction time: {t1:.1f} min")
    save_json(output_path, features)
    return pd.DataFrame(features)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--input_dir", type=str)
    parser.add_argument("-j", "--datajson", type=str)
    parser.add_argument("-o", "--output", type=str)
    parser.add_argument("-d", "--dilation", type=int)
    parser.add_argument("-r", "--region", type=str)
    parser.add_argument("-p", "--param", type=str)
    parser.add_argument("-t", "--tmpp", type=str)
    args = parser.parse_args()

    extract_all(
        args.param, 
        Path(args.input_dir), 
        args.datajson, 
        args.output, 
        dilation_factor=args.dilation, 
        region=args.region,
        tmpp=args.tmpp)

    