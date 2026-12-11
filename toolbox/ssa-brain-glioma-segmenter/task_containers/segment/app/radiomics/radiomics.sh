#!/bin/bash

#SBATCH -J radio0
#SBATCH -p gpu
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --time=1-0

module load anaconda3/23.1.0
# module load cuda/11.8.0-dvqpout
conda activate zj-py39

cd /home/zjiang/brats_isbi_goat2024/radiomics

echo 'Start---------'
date
echo '--------------'

fold=0
python feature_extraction.py \
    -i "/scratch/zjiang/brats_isbi_2024" \
    -j "../datalist/brats-goat-isbi24_f$fold.json" \
    -o "radiomics_f$fold.json" \
    -p "params.yaml" -d 1 -r wt -t "/scratch/zjiang/brats_isbi_2024/radiomics_tmp"

echo 'End------------'
date
echo '---------------'

