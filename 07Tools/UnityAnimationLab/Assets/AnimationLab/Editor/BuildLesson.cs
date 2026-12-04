using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class BuildLesson {
    const string Root = "Assets/AnimationLab/";
    const string SceneFile = Root + "RocketLab.unity";
    [MenuItem("Tools/Animation Lab/Open Rocket Lab")]
    public static void Open() {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        if (File.Exists(SceneFile)) { EditorSceneManager.OpenScene(SceneFile); return; }
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var camera = new GameObject("Camera").AddComponent<Camera>();
        camera.orthographic = true; camera.orthographicSize = 3.4f;
        camera.transform.position = new Vector3(0, 0, -10);
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = new Color(.05f, .10f, .15f);
        var lesson = new GameObject("AnimationLesson").AddComponent<AnimationLesson>();
        lesson.hull = new GameObject("Rocket").AddComponent<SpriteRenderer>();
        lesson.blue = ImportSprite("Rocket"); lesson.coral = ImportSprite("Coral");
        lesson.hull.sprite = lesson.blue;
        lesson.shortPress = Clip("Press20ms", .02f);
        lesson.longPress = Clip("Press50ms", .05f);
        lesson.skeletonJson = AssetDatabase.LoadAssetAtPath<TextAsset>(Root+"Spine/Rig.json");
        lesson.atlasText = AssetDatabase.LoadAssetAtPath<TextAsset>(Root+"Spine/Rig.atlas.txt");
        lesson.burst = new GameObject("Impact").AddComponent<ParticleSystem>();
        var main = lesson.burst.main;
        main.playOnAwake = false; main.loop = false; main.startLifetime = .32f;
        main.startSpeed = 3; main.startSize = .13f; main.startColor = new Color(1, .75f, .16f);
        var emission = lesson.burst.emission; emission.rateOverTime = 0;
        emission.SetBursts(new[] { new ParticleSystem.Burst(0, (short)18) });
        var shape = lesson.burst.shape; shape.shapeType = ParticleSystemShapeType.Circle; shape.radius = .1f;
        var renderer = lesson.burst.GetComponent<ParticleSystemRenderer>();
        renderer.sharedMaterial = AssetDatabase.GetBuiltinExtraResource<Material>("Default-ParticleSystem.mat");
        renderer.sortingOrder = 2;
        EditorSceneManager.SaveScene(scene, SceneFile);
        AssetDatabase.SaveAssets();
    }
    static Sprite ImportSprite(string name) {
        var path = Root+"Art/"+name+".png";
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        importer.textureType = TextureImporterType.Sprite;
        importer.spriteImportMode = SpriteImportMode.Single;
        importer.spritePixelsPerUnit = 400;
        importer.alphaIsTransparency = true;
        importer.SaveAndReimport();
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }
    static AnimationClip Clip(string name, float hold) {
        var path = Root + name + ".anim";
        var existing = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
        if (existing) return existing;
        var clip = new AnimationClip { name = name, frameRate = 100 };
        var curve = new AnimationCurve(new Keyframe(0, 1), new Keyframe(.08f, .9f),
            new Keyframe(.08f+hold, .9f), new Keyframe(.20f, 1.05f), new Keyframe(.26f, 1));
        foreach (var axis in new[] { "x", "y", "z" })
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve("", typeof(Transform), "m_LocalScale."+axis), curve);
        AssetDatabase.CreateAsset(clip, path);
        return clip;
    }
}
