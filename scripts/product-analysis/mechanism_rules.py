"""Product statements gated by direct same-build calls, without carrying numerical settings forward."""

# Each row requires every named edge from its caller before the statement is shown.
RULES = {
    "attack_event": [
        ("入口","AttackEventIcon.OnClick",["AttackEventManager.TryPushDialog"],"首页活动图标会尝试打开活动面板。"),
        ("玩法","AttackEventGameModel.TryEnterAttackLevel",["AttackEventGameModel.get_HasEnoughCollectablesForLevelEntry","AttackEventGameModel.get_LevelEntryCost","AttackEventProgress.SetCollectableCount"],"进入专属关卡前检查收集物余额，并按入场成本更新余额。"),
        ("奖励","AttackEventGameModel.ClaimStepRewards",["AttackEventConfigHelper.GetRewardsOfStep","UserManager.AddInventoryPackage"],"阶段结算从奖励配置读取该步奖励，随后写入玩家库存。"),
    ],
    "milestone_offer": [
        ("入口","MilestoneOfferManager.OnAreaUnlocked",["MilestoneOfferManager.TryStartOffer","MilestoneOfferManager.get_ShouldShowDialog","MilestoneOfferManager.PushDialog"],"区域解锁时尝试开启礼包，符合展示条件才推送弹窗。"),
        ("触发","MilestoneOfferManager.TryStartOffer",["MilestoneOfferManager.get_HasEnoughLevelToJoin","MilestoneOfferManager.get_HasEnoughAreaToJoin","MilestoneOfferConfigHelper.ApplyServerConfigToUser"],"开启时核对主线和区域进度，并应用服务端分组配置；本版门槛数值待核。"),
        ("奖励","MilestoneOfferManager.GetRewards",["MilestoneOfferProgress.get_Segment","MilestoneOfferConfigHelper.GetRewards"],"礼包按玩家当前分组查奖励。"),
        ("购买","MilestoneOfferShopMenuPackageView.OnPurchaseResultReceived",["PurchaseResult.get_IsSuccess","MilestoneOfferManager.FinishPurchase"],"商店套餐收到购买结果后检查成功状态并处理购买完成。"),
    ],
    "second_merge": [
        ("玩法","SecondMergeManager.WonLevel",["SecondMergeGameModel.UpdateCollectableCount","SecondMergeData.AddCollectedTicketsAfterLastDialogOpenCount"],"普通关胜利后更新活动收集数量，并累计上次打开面板后获得的票券。"),
        ("奖励","SecondMergeGameModel.ClaimStepRewards",["SecondMergeConfigHelper.GetRewardsOfStep","UserManager.AddInventoryPackage"],"按阶段读取奖励，转为库存包发放。"),
    ],
    "hidden_temple": [
        ("玩法","HiddenTempleManager.WonLevel",["HiddenTempleManager.TryUpdateAxeCount","HiddenTempleManager.TrySetIconNotificationForEnoughPickaxe"],"胜利结算更新镐的数量，达到条件时尝试提醒玩家返回活动。"),
        ("奖励","HiddenTempleConfig.GetRewards",["HiddenTempleConfig.get_currentStages"],"奖励读取会访问当前阶段配置，具体奖量按阶段核对。"),
    ],
    "puzzle_break": [
        ("玩法","PuzzleBreakManager.WonLevel",["PuzzleBreakProgress.SetCollectableCount","PuzzleBreakHelper.get_HasEnoughPiecesForCurrentPuzzle","PuzzleBreakData.SetShouldShowIconNotificationForEnoughPieces"],"胜利后更新收集进度，检查当前拼图的碎片是否足够，并据此设置图标提醒。"),
    ],
}


def supported_findings(group, methods):
    results=[]
    for topic,caller,targets,description in RULES.get(group,[]):
        observed={name for edge in methods.get(caller,{}).get("calls",[]) for name in edge["names"]}
        if set(targets)<=observed:
            results.append(dict(topic=topic,status="直接调用确认",text=description,refs=[caller]))
    return results
