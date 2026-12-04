using UnityEngine;
using DG.Tweening;

public sealed class AnimationLesson : MonoBehaviour {
    public Sprite blue, coral;
    public SpriteRenderer hull;
    public ParticleSystem burst;
    public AnimationClip shortPress, longPress;
    public TextAsset skeletonJson, atlasText;
    RocketRig rig;
    Sequence flight;
    AnimationClip playing;
    float clock;
    bool hover;
    void Awake() {
        rig = new RocketRig(skeletonJson.text, atlasText.text);
        Idle();
    }
    void ResetPose() {
        flight?.Kill();
        playing = null;
        hover = false;
        clock = 0;
        hull.transform.localPosition = Vector3.zero;
        hull.transform.localRotation = Quaternion.identity;
        hull.transform.localScale = Vector3.one;
        burst.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
    }
    void Idle() { ResetPose(); hover = true; }
    void Press(AnimationClip clip) { ResetPose(); playing = clip; }
    void Launch() {
        ResetPose();
        var t = hull.transform;
        t.localPosition = new Vector3(-1.65f, -1.1f, 0);
        t.localRotation = Quaternion.Euler(0, 0, -40);
        flight = DOTween.Sequence()
            .Append(t.DOMove(new Vector3(1.35f, 1.25f, 0), .36f).SetEase(Ease.InQuad))
            .AppendCallback(() => {
                burst.transform.position = t.position;
                burst.Play();
            })
            .Append(t.DOScale(1.10f, .08f)).Append(t.DOScale(1f, .13f));
    }
    void Update() {
        clock += Time.deltaTime;
        if (hover) {
            rig.Sample(clock, out float dy, out float angle);
            hull.transform.localPosition = new Vector3(0, dy / 100, 0);
            hull.transform.localRotation = Quaternion.Euler(0, 0, angle);
        } else if (playing != null) {
            playing.SampleAnimation(hull.gameObject, Mathf.Min(clock, playing.length));
            if (clock >= playing.length) playing = null;
        }
    }
    void OnGUI() {
        GUILayout.BeginArea(new Rect(16, 16, 165, 260), GUI.skin.box);
        GUILayout.Label("Rocket animation lab");
        if (GUILayout.Button("Press / 20 ms")) Press(shortPress);
        if (GUILayout.Button("Press / 50 ms")) Press(longPress);
        if (GUILayout.Button("Launch + impact")) Launch();
        if (GUILayout.Button("Spine / hover")) Idle();
        if (GUILayout.Button("Switch paint")) hull.sprite = hull.sprite == blue ? coral : blue;
        GUILayout.EndArea();
    }
    void OnDestroy() { flight?.Kill(); }
}
