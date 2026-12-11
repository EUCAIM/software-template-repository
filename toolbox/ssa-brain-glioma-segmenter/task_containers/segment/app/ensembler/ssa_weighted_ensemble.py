from pathlib import Path
import numpy as np
import nibabel as nib
import os

def convert_npz_mednext(npz_path, pkl_path, save_nifti=False, nifti_dir=Path('./tmp_prob_nifti'), suffix='mednext'):
    npz = np.load(npz_path, allow_pickle=True)
    pkl = np.load(pkl_path, allow_pickle=True)
    prob = npz[npz.files[0]].astype(np.float32)
    bbox = pkl['crop_bbox']
    shape_original_before_cropping = pkl['original_size_of_raw_data']
    out_list = []
    for i in range(0, prob.shape[0]):
        if bbox is not None:    
            seg_old_size = np.zeros(shape_original_before_cropping, dtype=np.float16)
            for c in range(3):
                bbox[c][1] = np.min((bbox[c][0] + prob[i].shape[c], shape_original_before_cropping[c]))
            seg_old_size[bbox[0][0]:bbox[0][1], bbox[1][0]:bbox[1][1], bbox[2][0]:bbox[2][1]] = prob[i]
        else:
            seg_old_size = prob[i]
        out = np.swapaxes(seg_old_size, 0, 2)
        out_list.append(out)
        if save_nifti:
            if not nifti_dir.exists():
                nifti_dir.mkdir(parents=True)
            nib.save(
                nib.Nifti1Image(out.astype(np.float32), affine=np.eye(4)), 
                nifti_dir / f"{npz_path.name.split('.npz')[0]}_{i}_{suffix}.nii.gz"
            )
    
    return np.stack(out_list, axis=0).astype(np.float32)


def convert_npz_nnunet(npz_path, save_nifti=False, nifti_dir=Path('./tmp_prob_nifti'), suffix='nnunet'):
    npz = np.load(npz_path, allow_pickle=True)
    prob = npz[npz.files[0]].astype(np.float32)
    out_list = []
    #print(prob.shape)
    for i in range(0, prob.shape[0]):
        out = np.swapaxes(prob[i], 0, 2)
        out_list.append(out)
        if save_nifti:
            if not nifti_dir.exists():
                nifti_dir.mkdir(parents=True)
            nib.save(
                nib.Nifti1Image(out.astype(np.float32), affine=np.eye(4)), 
                nifti_dir / f"{npz_path.name.split('.npz')[0]}_{i}_{suffix}.nii.gz"
            )
    
    return np.stack(out_list, axis=0).astype(np.float32)


def ssa_ensemble(
    nnunet_npz_path_list,
    mednext_npz_path_list,
    mednext_pkl_path_list,
    ensembled_path, 
    input_img,
    weights=[1.0, 1.0],
    to_region=True,
):
    if not ensembled_path.exists():
        ensembled_path.mkdir(parents=True)
        
    case = nnunet_npz_path_list[0].name.split('.npz')[0]
    print(f"Ensemble {case}")
        
    if os.path.exists(ensembled_path / f"{case}.nii.gz"):
        return ensembled_path / f"{case}.nii.gz"

    # nnunet
    prob_nnunet = convert_npz_nnunet(nnunet_npz_path_list[0])
    print(f"Probabilities nnUNet: {prob_nnunet.shape}")
    # mednext
    prob_mednext = convert_npz_mednext(mednext_npz_path_list[0], mednext_pkl_path_list[0])
    print(f"Probabilities MedNeXt: {prob_mednext.shape}")

    if to_region:
        out = prob_mednext
        region = np.zeros_like(out[1:,...], dtype=np.float32)
        #0:bg, 1:NCR, 2:ED, 3:ET
        # get WT
        region[0, ...] = (out[1, ...] + out[2, ...] + out[3, ...])
        # get TC
        # need: WT-ED = 123-2 = 1, 3
        # ignore 0, 2
        region[1, ...] =  (out[1, ...] + out[3, ...])
        # get ET
        region[2, ...] = out[3, ...]
    
        prob_mednext= region
    
    prob =  weights[0] * prob_nnunet + weights[1] * prob_mednext
    prob /= sum(weights)
    
    seg = (prob > 0.5).astype(np.int8)
    seg_out = np.zeros_like(seg[0])
    seg_out[seg[0] == 1] = 2 #(1,2,3) --> 222
    seg_out[seg[1] == 1] = 1 #(1,3) --> 121
    seg_out[seg[2] == 1] = 3 # (3) -->123
    print(f"Seg: {seg_out.shape}")

    # save seg
    img = nib.load(input_img)
    nib.save(nib.Nifti1Image(seg_out.astype(np.int8), img.affine), ensembled_path / f"{case}.nii.gz")
    return ensembled_path / f"{case}.nii.gz"

def batch_ssa_ensemble(
    nnunet_pred_dirs,
    mednext_pred_dirs,
    input_img_dir, 
    ensembled_dir, 
    weights=[1.0, 1.0],
    cv=False,
):
    if not ensembled_dir.exists():
        ensembled_dir.mkdir(parents=True)
    
    if cv:
        # Get files inside each of the nnunet_pred_dirs items
        cases = [[case_path.name[:-7] for case_path in pred_dir.iterdir() if str(case_path).endswith(".nii.gz")] for pred_dir in nnunet_pred_dirs]
        
        for f in range(len(cases)):
            for case in cases[f]:
                nnunet_npz_path_list = [nnunet_pred_dirs[f] / f"{case}.npz"]
                mednext_npz_path_list = [mednext_pred_dirs[f] / f"{case}.npz"]
                mednext_pkl_path_list = [mednext_pred_dirs[f] / f"{case}.pkl"]

                saved_path = ssa_ensemble(
                    nnunet_npz_path_list, 
                    mednext_npz_path_list, 
                    mednext_pkl_path_list, 
                    ensembled_dir, 
                    input_img_dir / case / f"{case}-t1n.nii.gz", 
                    weights=weights
                )
                print(f"Saved {saved_path}")
        
    else:
        cases = [case_path.name for case_path in input_img_dir.iterdir() if case_path.is_dir()]
    
        for case in cases:
            nnunet_npz_path_list = [pred / f"{case}.npz" for pred in nnunet_pred_dirs]
            mednext_npz_path_list = [pred / f"{case}.npz" for pred in mednext_pred_dirs]
            mednext_pkl_path_list = [pred / f"{case}.pkl" for pred in mednext_pred_dirs]

            saved_path = ssa_ensemble(
                nnunet_npz_path_list, 
                mednext_npz_path_list, 
                mednext_pkl_path_list, 
                ensembled_dir, 
                input_img_dir / case / f"{case}-t1n.nii.gz", 
                weights=weights
            )
            print(f"Saved {saved_path}")

# # usage
# if __name__ == '__main__':
#     root = Path('C:/Users/zhifa/Develop')
#     infer_dir = root / 'BraTS2024' / 'output'
#     task = 'ssa_stratified'
#     val_dir = root / 'BraTS2024-Data' / 'brats2024_ssa_val'

#     dest_dir = root / 'BraTS2024' / 'output' / task 
#     #swinunetr_pred_dirs = [dest_dir / f'swinunetr_e650_f{i}_label' for i in range(5)]
#     nnunet_pred_dirs = [dest_dir / f'nnunet_e200_f{i}_label' for i in range(5)]
#     mednext_pred_dirs = [dest_dir / f'mednext_e200_f{i}_label' for i in range(5)]
#     input_img_dir = val_dir
#     ensembled_dir = root / 'BraTS2024' / 'submission' / task / 'ssa_weighted_ensemble_label'
#     weights = [0.47112, 0.52888]

#     batch_ssa_ensemble(
#         nnunet_pred_dirs, 
#         mednext_pred_dirs, 
#         input_img_dir, 
#         ensembled_dir, 
#         weights=weights
#     )

def main_cv():

    nnunet_pred_path = Path("/home/v363/v363397/media/nnUNet_results/Dataset022_BraTS2024-SSA/nnUNetTrainer_150epochs_CustomSplit_stratified_pretrained_GLI__nnUNetPlans_pretrained_GLI__3d_fullres")
    nnunet_pred_dirs = [nnunet_pred_path / f'fold_{i}' / 'validation' for i in range(5)]
    
    mednext_pred_path = Path("/home/v363/v363397/media/nnUNet_trained_models/nnUNet/3d_fullres/Task022_BraTS2024-SSA/nnUNetTrainerV2_MedNeXt_M_kernel3_150epochs_StratifiedSplit__nnUNetPlans_pretrained_SSA")
    mednext_pred_dirs = [mednext_pred_path / f'fold_{i}' / 'validation_raw' for i in range(5)]
    
    input_img_dir = Path("/home/v363/v363397/stay/brats2024/data/MICCAI-BraTS2024-SSA/ASNR-MICCAI-BraTS2023-SSA-Challenge-TrainingData_V2")
    ensembled_dir = Path("/home/v363/v363397/stay/brats2024/Task099a_postprocessed_cv/SSA/ensembled_preds_cv_new_weights_ago1")
    
    # weights = [0.47112, 0.52888]
    weights = [0.47224, 0.52776]

    batch_ssa_ensemble(
        nnunet_pred_dirs, 
        mednext_pred_dirs, 
        input_img_dir, 
        ensembled_dir, 
        weights=weights,
        cv=True
    )
    
def main_val():
    
    nnunet_pred_path = Path("/home/v363/v363397/stay/brats2024/Task013_BraTS2024-SSA_nnUNet_SS/6c_predict_pretrained_GLI/predicted/folds")
    nnunet_pred_dirs = [nnunet_pred_path / "nnUNetTrainer_150epochs_CustomSplit_stratified_pretrained_GLI/3d_fullres"]
    
    mednext_pred_path = Path("/home/v363/v363397/stay/brats2024/Task013_BraTS2024-SSA_MedNeXt_SS/6_predict_pretrainedGLI/predicted/folds")
    mednext_pred_dirs = [mednext_pred_path / "nnUNetTrainerV2_MedNeXt_M_kernel3_150epochs_StratifiedSplit/3d_fullres"]
    
    input_img_dir = Path("/home/v363/v363397/stay/brats2024/data/MICCAI-BraTS2024-SSA/BraTS2024-SSA-Challenge-ValidationData")
    ensembled_dir = Path("/home/v363/v363397/stay/brats2024/Task099b_postprocessed_val/SSA/ensembled_preds_val_new_weights_ago1")
    
    # weights = [0.47112, 0.52888]
    weights = [0.47224, 0.52776]

    batch_ssa_ensemble(
        nnunet_pred_dirs, 
        mednext_pred_dirs, 
        input_img_dir, 
        ensembled_dir, 
        weights=weights
    )
    
# usage
if __name__ == '__main__':
    main_cv()
    main_val()