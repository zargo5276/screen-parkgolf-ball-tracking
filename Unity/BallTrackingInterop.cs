using System;
using System.Text;
using System.Runtime.InteropServices;
using UnityEngine;
using System.Collections;

public class BallTrackingInterop : MonoBehaviour
{
    [DllImport("BallTrackingDLL")]
    private static extern bool tracking_ready(
        [MarshalAs(UnmanagedType.LPStr)] string baseDir,
        out int readyX,
        out int readyY,
        out int readyFrame,
        out int lowerH,
        out int lowerS,
        out int lowerV,
        out int upperH,
        out int upperS,
        out int upperV,
        out bool useShapeDetect,
        out int ballState);

    [DllImport("BallTrackingDLL")]
    private static extern bool tracking_shot(
        [MarshalAs(UnmanagedType.LPStr)] string baseDir,
        int readyX,
        int readyY,
        int readyFrame,
        int lowerH,
        int lowerS,
        int lowerV,
        int upperH,
        int upperS,
        int upperV,
        bool useShapeDetect,
        out float speed,
        out float angleDeg,
        [MarshalAs(UnmanagedType.LPStr)] StringBuilder direction,
        int directionBufferSize,
        out int ballState);

    public BallStateReceiver ballStateReceiver;
    public BallVelocityReceiver ballVelocityReceiver;

    private string baseDir;
    private bool hasShownReadyFeedback = false;
    private bool hasShownShotFeedback = false;

    private void Start()
    {
        baseDir = Application.dataPath + "/Plugins/x86_64/camSetResult";

        // 게임 시작 시 상태 초기화
        ballStateReceiver?.SetBallState(-1);
        GameStateManager.Instance?.SetState(GameState.None);

        StartCoroutine(TrackBallState());
    }

    private IEnumerator TrackBallState()
    {
        // 초기 대기: 오탐 방지
        yield return new WaitForSeconds(2f);

        while (true)
        {
            bool readySuccess = tracking_ready(
                baseDir,
                out int readyX,
                out int readyY,
                out int readyFrame,
                out int lowerH,
                out int lowerS,
                out int lowerV,
                out int upperH,
                out int upperS,
                out int upperV,
                out bool useShapeDetect,
                out int readyBallState);

            Debug.Log($"[DEBUG] tracking_ready → success: {readySuccess}, ballState: {readyBallState}");

            if (readySuccess)
            {
                if (readyBallState == 0)
                {
                    if (!hasShownReadyFeedback)
                    {
                        Debug.Log("✅ Ready 상태 진입");
                        hasShownReadyFeedback = true;
                        ballStateReceiver?.SetBallState(0);
                        GameStateManager.Instance?.SetState(GameState.Ready);
                    }

                    // Ready 이후 Shot 감지
                    StringBuilder directionBuffer = new StringBuilder(32);
                    bool shotSuccess = tracking_shot(
                        baseDir,
                        readyX, readyY, readyFrame,
                        lowerH, lowerS, lowerV,
                        upperH, upperS, upperV,
                        useShapeDetect,
                        out float speed,
                        out float angleDeg,
                        directionBuffer,
                        directionBuffer.Capacity,
                        out int shotBallState);

                    if (shotSuccess && shotBallState == 1 && !hasShownShotFeedback)
                    {
                        Debug.Log("🏌️ Shot 감지됨");
                        ballStateReceiver?.SetBallState(1);
                        GameStateManager.Instance?.SetState(GameState.Shot);
                        ballVelocityReceiver?.ApplyBallPhysics(speed, angleDeg);
                        hasShownShotFeedback = true;
                    }
                }
                else
                {
                    Debug.Log("📛 공은 감지됐지만 Ready 상태가 아님 (ballState != 0)");
                }
            }
            else
            {
                Debug.Log("❌ tracking_ready 실패 - ROI, 보정, 카메라 설정 확인 필요");
            }

            // 상태가 Ready나 Shot이 아니라면 Idle 상태 유지
            if (ballStateReceiver?.GetBallState() != -1 &&
                (!readySuccess || readyBallState != 0))
            {
                ballStateReceiver?.SetBallState(-1);
                GameStateManager.Instance?.SetState(GameState.None);
            }

            yield return new WaitForSeconds(0.5f);
        }
    }
}
