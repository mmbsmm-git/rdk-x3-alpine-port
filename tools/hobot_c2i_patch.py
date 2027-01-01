#!/usr/bin/env python3
"""C2i: final slice. strncpy -> strscpy (7.3 removed strncpy), and the ASoC
platform/codec -> component structural migration using real v7.3 APIs.
Every mapping cites a v7.3 definition; downgrades are recorded explicitly.
"""
import json, os, re

K = "bsp/linux-7.3"
log = []

EVIDENCE = [
    {"issue": "strncpy removed in 7.3", "fix": "strscpy",
     "evidence": "v7.3 include/linux/string.h:110 (#define strscpy); no strncpy declaration"},
    {"issue": "snd_soc_platform_driver removed", "fix": "snd_soc_component_driver",
     "evidence": "v7.3 include/sound/soc-component.h:69-160"},
    {"issue": "devm_snd_soc_register_platform removed", "fix": "devm_snd_soc_register_component(dev, cd, NULL, 0)",
     "evidence": "v7.3 include/sound/soc.h:460-462"},
    {"issue": "snd_soc_unregister_platform removed", "fix": "snd_soc_unregister_component",
     "evidence": "v7.3 include/sound/soc.h:463"},
    {"issue": "snd_soc_register_codec/unregister_codec removed",
     "fix": "devm_snd_soc_register_component / snd_soc_unregister_component",
     "evidence": "v7.3 include/sound/soc.h:460-464"},
    {"issue": "snd_soc_pcm_runtime.platform removed",
     "fix": "rtd->dev + dev_get_drvdata (SEMANTIC APPROXIMATION)",
     "evidence": "v7.3 include/sound/soc.h:1139-1143 (dev), :1192-1193 (rtd_to_cpu/codec)"},
    {"issue": "snd_pcm_ops.copy_user removed", "fix": "drop (FUNCTIONAL DOWNGRADE)",
     "evidence": "v7.3 include/sound/pcm.h:55-79 has .copy with iov_iter, not .copy_user"},
    {"issue": "snd_pcm_substream.buf removed", "fix": "runtime->dma_area (SEMANTIC APPROXIMATION)",
     "evidence": "v7.3 include/sound/pcm.h:435"},
    {"issue": "snd_soc_component_driver has no .ops",
     "fix": "generated forwarding wrappers over the existing snd_pcm_ops",
     "evidence": "v7.3 include/sound/soc-component.h:80-157 flat callbacks; include/sound/pcm.h:55-79"},
]

def ed(path, fn, note):
    p = os.path.join(K, path)
    s = open(p, errors='replace').read(); s2 = fn(s)
    if s2 != s:
        open(p, 'w').write(s2); log.append({"file": path, "op": note, "applied": True})
    else: log.append({"file": path, "op": note, "applied": False})

def sub(path, old, new):
    ed(path, (lambda s, o=old, n=new: s.replace(o, n)), f"sub {old[:50]}")

# ---- 1. strncpy -> strscpy ----
sub("drivers/clk/hobot/dmc-clk.c", "strncpy(", "strscpy(")

# ---- 2. hobot_codec.c -> component ----
cp = "sound/soc/hobot/hobot_codec.c"
def codec(s):
    s = s.replace("static const struct snd_soc_codec_driver soc_dummy_codec;",
                  "/* C2i: 7.3 removed snd_soc_codec_driver (soc-component.h:69) */\n"
                  "static const struct snd_soc_component_driver soc_dummy_component;")
    s = s.replace("snd_soc_register_codec(&pdev->dev, &soc_dummy_codec,",
                  "devm_snd_soc_register_component(&pdev->dev, &soc_dummy_component,")
    s = s.replace("snd_soc_unregister_codec(&pdev->dev);",
                  "snd_soc_unregister_component(&pdev->dev);")
    return s
ed(cp, codec, "codec -> component")

# ---- 3. hobot-i2s-dma.c -> component ----
ip = "sound/soc/hobot/hobot-i2s-dma.c"
def dma(s):
    # rtd helpers (C2f only replaced literal "rtd->cpu_dai")
    s = re.sub(r'\b(\w+)->cpu_dai\b', r'snd_soc_rtd_to_cpu(\1, 0)', s)
    s = re.sub(r'snd_soc_platform_get_drvdata\(\s*(\w+)->platform\s*\)',
               r'dev_get_drvdata(\1->dev)', s)
    s = re.sub(r'\b(\w+)->platform->dev\b', r'\1->dev', s)
    s = s.replace("substream->buf", "substream->runtime->dma_area")
    # 7.3 snd_pcm_ops has no copy_user; drop with explicit marker
    s = s.replace("\t.copy_user = hobot_copy_usr,\n",
                  "\t/* C2i: 7.3 snd_pcm_ops has no .copy_user; custom copy path NOT migrated */\n")
    # platform driver -> component driver with forwarding wrappers
    wrap = r'''/* C2i: 7.3 snd_soc_component_driver has flat PCM callbacks
 * (soc-component.h:80-157), not .ops. Forward to the existing snd_pcm_ops. */
static int c2i_open(struct snd_soc_component *c, struct snd_pcm_substream *s)
{ return i2sidma_ops.open(s); }
static int c2i_close(struct snd_soc_component *c, struct snd_pcm_substream *s)
{ return i2sidma_ops.close(s); }
static int c2i_ioctl(struct snd_soc_component *c, struct snd_pcm_substream *s,
		     unsigned int cmd, void *arg)
{ return i2sidma_ops.ioctl(s, cmd, arg); }
static int c2i_trigger(struct snd_soc_component *c, struct snd_pcm_substream *s, int cmd)
{ return i2sidma_ops.trigger(s, cmd); }
static snd_pcm_uframes_t c2i_pointer(struct snd_soc_component *c,
				     struct snd_pcm_substream *s)
{ return i2sidma_ops.pointer(s); }
static int c2i_mmap(struct snd_soc_component *c, struct snd_pcm_substream *s,
		    struct vm_area_struct *vma)
{ return i2sidma_ops.mmap(s, vma); }
static int c2i_hw_params(struct snd_soc_component *c, struct snd_pcm_substream *s,
			 struct snd_pcm_hw_params *p)
{ return i2sidma_ops.hw_params(s, p); }
static int c2i_hw_free(struct snd_soc_component *c, struct snd_pcm_substream *s)
{ return i2sidma_ops.hw_free(s); }
static int c2i_prepare(struct snd_soc_component *c, struct snd_pcm_substream *s)
{ return i2sidma_ops.prepare(s); }

'''
    s = s.replace("static struct snd_soc_platform_driver asoc_i2sidma_platform[10] = {",
                  wrap + "static struct snd_soc_component_driver asoc_i2sidma_component[10] = {")
    s = s.replace("\t\t.ops = &i2sidma_ops,\n",
                  "\t\t.open = c2i_open,\n\t\t.close = c2i_close,\n"
                  "\t\t.ioctl = c2i_ioctl,\n\t\t.trigger = c2i_trigger,\n"
                  "\t\t.pointer = c2i_pointer,\n\t\t.mmap = c2i_mmap,\n"
                  "\t\t.hw_params = c2i_hw_params,\n\t\t.hw_free = c2i_hw_free,\n"
                  "\t\t.prepare = c2i_prepare,\n")
    s = s.replace("asoc_i2sidma_platform", "asoc_i2sidma_component")
    s = s.replace("devm_snd_soc_register_platform(&pdev->dev,\n\t\t\t\t\t      &asoc_i2sidma_component[id]);",
                  "devm_snd_soc_register_component(&pdev->dev,\n\t\t\t\t\t       &asoc_i2sidma_component[id], NULL, 0);")
    s = s.replace("snd_soc_unregister_platform(&pdev->dev);",
                  "snd_soc_unregister_component(&pdev->dev);")
    return s
ed(ip, dma, "platform -> component + rtd helpers")

rep = {"stage": "C2i: strscpy + ASoC platform/codec -> component migration",
       "evidence": EVIDENCE, "operations": log,
       "functional_downgrades": [
           "custom .copy_user PCM path NOT migrated (7.3 uses iov_iter-based .copy)",
           "rtd->platform -> rtd->dev/dev_get_drvdata is a semantic approximation",
           "substream->buf -> runtime->dma_area is a semantic approximation",
           "devm_ registration combined with explicit unregister in remove needs review"],
       "caveat": "compile-level only; audio runtime behaviour unverified; no hardware validation"}
json.dump(rep, open("report/c2i_patches.json", 'w'), indent=2)
print(json.dumps(rep, indent=2))
