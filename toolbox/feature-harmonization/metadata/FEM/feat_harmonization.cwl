cwlVersion: v1.2
class: FEMTask

id: feat-harmonization
label: Radiomics Feature Harmonization
doc: A Python tool that perform harmonization at the imaging feature-level, using either ComBat or M-ComBat. 

requirements:
  - class: DockerRequirement
    dockerPull: harbor.eucaim.cancerimage.eu/processing-tools/feat_harmonization:1.6

inputs:
  input_dir:
    type: Directory
    doc: Directory containing the radiomics.csv and the metadata.csv files.
    required: true
    default: null
    hidden: false
    source: user
    inputBinding:
      position: 1
      prefix: -i
      separate: true

  output_dir:
    type: Directory
    doc: Directory where the output  files will be written
    default: null
    required: true
    hidden: false
    source: user
    inputBinding:
      position: 2
      prefix: -o
      separate: true

  manufacturer_model_as_center_effect:
    type: boolean
    doc: If specified, the manufacturer *model* variable will be used as center-effect. Otherwise we use the *manufacturer* variable
    default: false
    required: false
    hidden: false
    source: user
    inputBinding:
      position: 3
      prefix: -M

  use_combat:
    type: boolean
    doc: If specified, the ComBat method will be used. If not, the M-ComBat method will be used.
    default: false
    required: true
    hidden: false
    source: user
    inputBinding:
      position: 4
      prefix: -c

outputs:
  harmonized_radiomics:
    type: File
    doc: CSV file containing the harmonized radiomics feature values
    outputBinding:
      glob: $(inputs.output_dir)/harmonized_radiomics.csv

  harmonization_estimates:
    type: File
    doc: Python "pickle" file containing the estimates from the ComBat process
    outputBinding:
      glob: $(inputs.output_dir)/harmonization_estimates.pkl

  harmonization_info:
    type: File
    doc: Python "pickle" file containing the (debug) information from the ComBat process
    outputBinding:
      glob: $(inputs.output_dir)/harmonization_info.pkl

baseCommand: [python, /app/harmonization.py] # exactly the Dockerfile ENTRYPOINT

expectedExitCode: 0  

metadata:                 
  author: Elisavet Stamoulou, Aikaterini Dovrou
  version: "1.6"
  orchestrator:
    network: overlay
