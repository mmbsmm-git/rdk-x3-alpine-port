#!/usr/bin/env python3
"""C2j: final 21 errors, all in hobot-i2s-dma.c.
 - component_driver.pcm_new/pcm_free take an extra struct snd_soc_component *
   (v7.3 soc-component.h:92-95); forward via two wrappers.
 - pointer arithmetic on runtime->dma_area needs an explicit cast.
"""
import json, os

K = "bsp/linux-7.3"
P = os.path.join(K, "sound/soc/hobot/hobot-i2s-dma.c")

def main():
    s = open(P).read()
    wrap = r'''/* C2j: 7.3 snd_soc_component_driver.pcm_new/pcm_free take an extra
 * struct snd_soc_component * (soc-component.h:92-95). Forward to the
 * official 4.14 callbacks. */
static int c2i_pcm_new(struct snd_soc_component *c, struct snd_soc_pcm_runtime *rtd)
{ return i2sidma_new(rtd); }
static void c2i_pcm_free(struct snd_soc_component *c, struct snd_pcm *pcm)
{ i2sidma_free(pcm); }

'''
    if "c2i_pcm_new" not in s:
        marker = "static struct snd_soc_component_driver asoc_i2sidma_component[10] = {"
        s = s.replace(marker, wrap + marker, 1)
    n1 = s.count(".pcm_new = i2sidma_new,")
    n2 = s.count(".pcm_free = i2sidma_free,")
    s = s.replace(".pcm_new = i2sidma_new,", ".pcm_new = c2i_pcm_new,")
    s = s.replace(".pcm_free = i2sidma_free,", ".pcm_free = c2i_pcm_free,")
    n3 = s.count("(buf - substream->runtime->dma_area)")
    s = s.replace("(buf - substream->runtime->dma_area)",
                  "((unsigned char *)buf - substream->runtime->dma_area)")
    open(P, 'w').write(s)
    rep = {"stage": "C2j: component pcm callbacks + pointer cast",
           "pcm_new_replaced": n1, "pcm_free_replaced": n2, "cast_fixed": n3,
           "evidence": [
               "v7.3 include/sound/soc-component.h:92-95 pcm_new/pcm_free signatures",
               "v7.3 include/sound/pcm.h:435 dma_area is unsigned char *"],
           "caveat": "compile-level; audio runtime semantics unverified"}
    json.dump(rep, open("report/c2j_patches.json", 'w'), indent=2)
    print(json.dumps(rep, indent=2))

if __name__ == '__main__':
    main()
