# -*- coding: utf-8 -*-
"""
Created on Thu Dec 11 16:25:53 2025

@author: Angel.BAUDON
"""
import pandas as pd, numpy as np, matplotlib.pyplot as plt, glob, scipy.stats as stat, os
from sklearn.linear_model import LinearRegression
from scipy.signal import savgol_filter

folder = r"C:\Angel.BAUDON\Exp\Data\0_SA DS project\Puff IAA & Glut"
if not os.path.exists(rf'{folder}\analysis'): os.makedirs(rf'{folder}\analysis')
writer = pd.ExcelWriter(rf'{folder}/analysis/analysis.xlsx')

protocol = 'Puff' if 'Puff' in folder else 'Incub'

stim_index, rec_len = (14, 60) if protocol == 'Puff' else (35, 300)
sampling_Hz = .2

for file in glob.glob(rf'{folder}\*.xlsx'):
    file_name = file.split('\\')[-1][:-5]
    print('\n\n', file_name)
    
    Amps = {}
    dFF0 = []
    # plt.figure()
    sheet_names = pd.ExcelFile(file).sheet_names
    for sheet, sheet_name in enumerate(sheet_names):
        
        print(sheet_name)
        
        raw = pd.read_excel(file, sheet_name=sheet).to_numpy()
        f = raw[:rec_len,1]-raw[:rec_len,0]
        f0 = np.nanmean(f[:stim_index])
        dff0 = (f-f0)/f0
        fltr = savgol_filter(dff0, 5, 1)
        while len(fltr) < rec_len : fltr = np.append(fltr, np.nan)

        x_ax = np.linspace(0, len(fltr)/sampling_Hz, len(fltr))
        
        plt.subplot(len(sheet_names), 1, sheet+1)
        plt.plot(x_ax, fltr, lw=.5)
        plt.ylim(-1, 3)


        Amps[sheet_name] = np.nanmax(fltr) if protocol =='Puff' else np.nanmean(fltr[154:178])
        dFF0.append(fltr)
    
    plt.savefig(rf'{folder}\analysis\{file_name} individual traces.pdf')
    plt.close()
    
    plt.figure()
    dFF0 = np.asarray(dFF0)
    mean, sem = np.nanmean(dFF0, axis=0), stat.sem(dFF0, axis=0, nan_policy='omit')
    plt.plot(x_ax, mean), plt.fill_between(x_ax, mean-sem, mean+sem, alpha=0.5)
    plt.xlabel('Time(s)'), plt.ylabel('dF/F0'), plt.legend()
    plt.savefig(rf'{folder}/analysis/{file_name}.pdf')
    plt.close()

    dct = {k:[v] for k,v in Amps.items()}
    pd.DataFrame(dct).to_excel(writer, sheet_name = file_name)
writer.save()  

    
        
