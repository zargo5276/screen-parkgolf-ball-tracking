using UnityEngine;
using UnityEngine.SceneManagement;
using System.Collections;

public class BallManager : MonoBehaviour
{
    public GameObject[] balls; // Ball_Hole1 ~ 5
    public GameObject[] flags; // Flag_Hole1 ~ 5 
    public FollowCamera followCamera; // 인스펙터에 연결
    public Vector3[] cameraOffsets;   // 홀별 카메라 오프셋 설정
    public MiniMapTracker miniMapTracker;

    private Transform[] startPoints;
    private int currentHole = 0;

    private BallStateReceiver stateReceiver;
    private BallVelocityReceiver velocityReceiver;

    private int lastState = -99;
    private bool isShotProcessing = false;

    void Awake()
    {
        startPoints = new Transform[balls.Length];
        for (int i = 0; i < balls.Length; i++)
        {
            GameObject sp = new GameObject("StartPoint_Hole" + (i + 1));
            sp.transform.position = balls[i].transform.position;
            sp.transform.rotation = balls[i].transform.rotation;
            startPoints[i] = sp.transform;
        }
    }

    void Start()
    {
        MoveBallToStart();
        StartCoroutine(CheckBallStateRoutine()); // 상태 확인 루틴 시작
    }

    IEnumerator CheckBallStateRoutine()
    {
        while (true)
        {
            yield return new WaitForSeconds(0.2f);

            if (stateReceiver == null)
                stateReceiver = GetCurrentBall().GetComponent<BallStateReceiver>();

            if (velocityReceiver == null)
                velocityReceiver = GetCurrentBall().GetComponent<BallVelocityReceiver>();

            if (stateReceiver != null)
            {
                int state = stateReceiver.GetBallState();

                if (state == 0 && lastState != 0)
                {
                    // ❌ GameStateManager 호출 제거
                    // ❌ GameStateManager.Instance.SetState(GameState.Ready);

                    lastState = 0;
                    isShotProcessing = false;
                }
                else if (state == 1 && !isShotProcessing)
                {
                    GameStateManager.Instance.SetState(GameState.Shot);

                    PlayHitEffect();

                    isShotProcessing = true;
                    lastState = 1;
                }
            }
        }
    }


    public void MoveBallToStart()
    {
        for (int i = 0; i < balls.Length; i++)
        {
            balls[i].SetActive(i == currentHole);

            // 디버그용 타격 초기화
            var hitter = balls[i].GetComponent<BallDebugHitter>();
            if (hitter != null)
            {
                hitter.ResetHit();
                hitter.flag = flags[i].transform;
            }

            if (i == currentHole)
            {
                balls[i].transform.position = startPoints[i].position;
                balls[i].transform.rotation = startPoints[i].rotation;

                Rigidbody rb = balls[i].GetComponent<Rigidbody>();
                if (rb != null)
                {
                    rb.linearVelocity = Vector3.zero;           // 이동 속도 초기화
                    rb.angularVelocity = Vector3.zero;    // 회전 속도 초기화
                    rb.Sleep();                           // Rigidbody를 수면 모드로 전환 (물리 중지)
                }

                if (followCamera != null)
                {
                    followCamera.SetTarget(balls[i].transform, flags[i].transform);

                    // 현재 홀의 카메라 오프셋 설정
                    if (cameraOffsets != null && i < cameraOffsets.Length)
                    {
                        followCamera.SetOffset(cameraOffsets[i]);
                    }
                }

                stateReceiver = balls[i].GetComponent<BallStateReceiver>();
                velocityReceiver = balls[i].GetComponent<BallVelocityReceiver>();
            }
        }

        if (miniMapTracker != null)
        {
            miniMapTracker.ballTarget = balls[currentHole].transform;
            miniMapTracker.flagTarget = flags[currentHole].transform;
        }
    }

    public void NextHole()
    {
        SceneManager.LoadScene("ParkGolfMapScene");
    }

    void PlayHitEffect()
    {
        GameObject ball = GetCurrentBall();
        var effect = ball.transform.Find("HitEffect")?.GetComponent<ParticleSystem>();
        if (effect != null)
        {
            effect.Play();
        }
    }

    public GameObject GetCurrentBall()
    {
        return balls[currentHole];
    }

    public int GetCurrentHoleIndex()
    {
        return currentHole;
    }
}
