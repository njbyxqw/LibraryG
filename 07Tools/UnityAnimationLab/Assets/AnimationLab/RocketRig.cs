using System.IO;
using Spine;

// Both Unity and the offline check use the same TS spine-csharp assembly.
public sealed class RocketRig {
    private sealed class AtlasTexture : TextureLoader {
        public void Load(AtlasPage page, string path) { }
        public void Unload(object texture) { }
    }
    readonly Skeleton skeleton;
    readonly Spine.Animation hover;
    readonly Bone body;
    public float Duration => hover.Duration;
    public RocketRig(string json, string atlasText) {
        var atlas = new Atlas(new StringReader(atlasText), "", new AtlasTexture());
        var data = new SkeletonJson(atlas).ReadSkeletonData(new StringReader(json));
        skeleton = new Skeleton(data);
        body = skeleton.FindBone("body");
        hover = data.FindAnimation("hover");
    }
    public void Sample(float seconds, out float height, out float rotation) {
        skeleton.SetToSetupPose();
        hover.Apply(skeleton, 0, seconds, true, null, 1, MixBlend.Replace, MixDirection.In);
        skeleton.UpdateWorldTransform(Skeleton.Physics.Update);
        height = body.WorldY;
        rotation = body.Rotation;
    }
}
