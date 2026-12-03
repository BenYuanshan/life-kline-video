"""Local, bounded rhythm feedback on actual audio-snapped candle times."""
import bisect, math
import cv2

def apply(im,t,g,c):
    if not 3<=t<c['events'][-1][1]:return im
    times=g['T']; k=bisect.bisect_right(times,t)-1
    if k<0:return im
    age=t-times[k]
    if age>=.17:return im
    q=g['q']; decay=(1-age/.17)**2
    x0,x1,y0,y1=map(q,(82,985,810,1480))
    roi=im[y0:y1,x0:x1]; h,w=roi.shape[:2]
    # Local chart pulse only, leave text and progress bar stationary.
    z=1+.012*decay; M=cv2.getRotationMatrix2D((w*.77,h*.5),0,z)
    roi[:]=cv2.warpAffine(roi,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return im
